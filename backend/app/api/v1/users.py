"""Staff account management (owner only). Always scoped to the owner's own hospital."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_permission
from app.api.v1.auth import user_out
from app.core.security import hash_password
from app.models.auth import Role, User
from app.models.enums import RoleName
from app.schemas.auth import UserOut
from app.schemas.user import ActiveUpdate, StaffCreate
from app.services.audit import log_event

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserOut])
def list_users(
    role: Optional[RoleName] = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    owner: User = Depends(require_permission("users:manage")),
):
    stmt = select(User).where(User.hospital_id == owner.hospital_id)
    if role:
        stmt = stmt.join(Role).where(Role.name == role.value)
    users = db.scalars(stmt.order_by(User.id).limit(limit).offset(offset)).unique()
    return [user_out(u) for u in users]


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_staff_user(
    body: StaffCreate, request: Request, db: Session = Depends(get_db),
    owner: User = Depends(require_permission("users:manage")),
):
    email = body.email.lower()
    if db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
    role = db.scalar(select(Role).where(Role.name == body.role.value))
    user = User(
        hospital_id=owner.hospital_id, role_id=role.id, email=email, phone=body.phone,
        full_name=body.full_name, password_hash=hash_password(body.password),
    )
    db.add(user)
    db.flush()
    log_event(db, action="user.create", request=request, user_id=owner.id, hospital_id=owner.hospital_id,
              entity_type="user", entity_id=user.id, details={"role": body.role.value})
    db.commit()
    db.refresh(user)
    return user_out(user)


@router.patch("/{user_id}/active", response_model=UserOut)
def set_user_active(
    user_id: int, body: ActiveUpdate, request: Request, db: Session = Depends(get_db),
    owner: User = Depends(require_permission("users:manage")),
):
    user = db.get(User, user_id)
    # 404 (not 403) for other hospitals' users so we don't reveal they exist.
    if user is None or user.hospital_id != owner.hospital_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if user.id == owner.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You cannot deactivate your own account")
    user.is_active = body.is_active
    log_event(db, action="user.activate" if body.is_active else "user.deactivate", request=request,
              user_id=owner.id, hospital_id=owner.hospital_id, entity_type="user", entity_id=user.id)
    db.commit()
    return user_out(user)
