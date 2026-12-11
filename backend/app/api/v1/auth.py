from datetime import timedelta

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.core.security import (
    DUMMY_HASH, as_aware, create_access_token, generate_refresh_token, hash_password,
    hash_token, utcnow, verify_password,
)
from app.models.auth import ConsentRecord, RefreshToken, Role, User
from app.models.enums import RoleName
from app.models.people import Patient
from app.models.tenancy import Hospital
from app.schemas.auth import (
    ChangePasswordRequest, LoginRequest, RegisterRequest, TokenResponse, UserOut,
)
from app.services.audit import client_ip, log_event

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE = "refresh_token"
PRIVACY_POLICY_VERSION = "1.0"
INVALID_CREDENTIALS = HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")


def user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id, full_name=user.full_name, email=user.email, phone=user.phone,
        role=user.role.name, hospital_id=user.hospital_id, is_active=user.is_active,
    )


def _issue_session(db: Session, user: User, request: Request, response: Response) -> str:
    """Create a refresh-token row + httpOnly cookie, return a fresh access token."""
    raw, hashed = generate_refresh_token()
    expires = utcnow() + timedelta(days=settings.refresh_token_expire_days)
    db.add(RefreshToken(
        user_id=user.id, token_hash=hashed, expires_at=expires,
        user_agent=(request.headers.get("user-agent") or "")[:255], ip_address=client_ip(request),
    ))
    response.set_cookie(
        REFRESH_COOKIE, raw, max_age=settings.refresh_token_expire_days * 86400,
        httponly=True, secure=settings.cookie_secure, samesite="lax", path="/api/v1/auth",
    )
    return create_access_token(user.id, user.role.name, user.hospital_id)


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register_patient(body: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    """Public self-registration. Always creates a PATIENT (staff are created by the owner)."""
    email = body.email.lower()
    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")

    if body.hospital_id is not None:
        hospital = db.get(Hospital, body.hospital_id)
    else:
        hospital = db.scalar(select(Hospital).where(Hospital.is_active.is_(True)).order_by(Hospital.id))
    if hospital is None or not hospital.is_active:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Hospital not found")

    role = db.scalar(select(Role).where(Role.name == RoleName.PATIENT.value))
    user = User(
        hospital_id=hospital.id, role_id=role.id, email=email, phone=body.phone,
        full_name=body.full_name, password_hash=hash_password(body.password),
    )
    db.add(user)
    db.flush()

    patient = Patient(
        hospital_id=hospital.id, user_id=user.id, full_name=body.full_name, phone=body.phone,
        date_of_birth=body.date_of_birth, gender=body.gender.value if body.gender else None,
        notification_preferences={"in_app": True, "email": True, "sms": False, "whatsapp": False, "push": False},
    )
    db.add(patient)
    db.flush()
    patient.mrn = f"MRN{hospital.id:02d}{patient.id:06d}"

    db.add(ConsentRecord(
        user_id=user.id, consent_type="privacy_policy", policy_version=PRIVACY_POLICY_VERSION,
        granted=True, ip_address=client_ip(request),
    ))
    log_event(db, action="auth.register", request=request, user_id=user.id, hospital_id=hospital.id,
              entity_type="user", entity_id=user.id)
    db.commit()
    db.refresh(user)
    return user_out(user)


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email = body.email.lower()
    user = db.scalar(select(User).where(User.email == email))

    if user is None:
        verify_password(body.password, DUMMY_HASH)  # equalise timing
        log_event(db, action="auth.login_failed", request=request, details={"reason": "unknown_email"})
        db.commit()
        raise INVALID_CREDENTIALS

    locked_until = as_aware(user.locked_until)
    if locked_until and locked_until > utcnow():
        log_event(db, action="auth.login_blocked", request=request, user_id=user.id, hospital_id=user.hospital_id)
        db.commit()
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            "Account temporarily locked after too many failed attempts. Try again later.")

    if not verify_password(body.password, user.password_hash) or not user.is_active:
        user.failed_login_count += 1
        if user.failed_login_count >= settings.max_failed_logins:
            user.locked_until = utcnow() + timedelta(minutes=settings.lockout_minutes)
            user.failed_login_count = 0
        log_event(db, action="auth.login_failed", request=request, user_id=user.id, hospital_id=user.hospital_id)
        db.commit()
        raise INVALID_CREDENTIALS

    user.failed_login_count = 0
    user.locked_until = None
    user.last_login_at = utcnow()
    token = _issue_session(db, user, request, response)
    log_event(db, action="auth.login", request=request, user_id=user.id, hospital_id=user.hospital_id)
    db.commit()
    return TokenResponse(access_token=token, user=user_out(user))


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request, response: Response, db: Session = Depends(get_db),
    refresh_token: str | None = Cookie(default=None),
):
    """Rotate the refresh token (old one is revoked) and return a new access token."""
    if not refresh_token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No session")
    row = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hash_token(refresh_token)))
    if row is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid session")

    if row.revoked_at is not None:
        # A revoked token being reused suggests theft: kill every session of this user.
        db.execute(update(RefreshToken).where(RefreshToken.user_id == row.user_id, RefreshToken.revoked_at.is_(None))
                   .values(revoked_at=utcnow()))
        log_event(db, action="auth.refresh_reuse_detected", request=request, user_id=row.user_id)
        db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid session")

    user = db.get(User, row.user_id)
    if as_aware(row.expires_at) <= utcnow() or user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Session expired")

    row.revoked_at = utcnow()
    token = _issue_session(db, user, request, response)
    db.commit()
    return TokenResponse(access_token=token, user=user_out(user))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request, response: Response, db: Session = Depends(get_db),
    refresh_token: str | None = Cookie(default=None),
):
    if refresh_token:
        row = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hash_token(refresh_token)))
        if row and row.revoked_at is None:
            row.revoked_at = utcnow()
            log_event(db, action="auth.logout", request=request, user_id=row.user_id)
            db.commit()
    response.delete_cookie(REFRESH_COOKIE, path="/api/v1/auth")


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user_out(user)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    body: ChangePasswordRequest, request: Request, db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    user.password_hash = hash_password(body.new_password)
    # Sign out everywhere else.
    db.execute(update(RefreshToken).where(RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None))
               .values(revoked_at=utcnow()))
    log_event(db, action="auth.password_changed", request=request, user_id=user.id, hospital_id=user.hospital_id)
    db.commit()
