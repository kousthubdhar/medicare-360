from app.models import AuditLog, ConsentRecord, Patient
from conftest import PASSWORD

REGISTER = {
    "full_name": "Asha Patient", "email": "asha@example.com", "phone": "9876543210",
    "password": PASSWORD, "consent_privacy": True,
}


def test_register_creates_patient_profile_and_consent(client, db_session):
    r = client.post("/api/v1/auth/register", json=REGISTER)
    assert r.status_code == 201
    assert r.json()["role"] == "patient"
    patient = db_session.query(Patient).one()
    assert patient.mrn.startswith("MRN01")
    assert db_session.query(ConsentRecord).filter_by(consent_type="privacy_policy", granted=True).count() == 1
    assert db_session.query(AuditLog).filter_by(action="auth.register").count() == 1


def test_register_rejects_duplicate_email_case_insensitive(client):
    client.post("/api/v1/auth/register", json=REGISTER)
    r = client.post("/api/v1/auth/register", json={**REGISTER, "email": "ASHA@example.com"})
    assert r.status_code == 409


def test_register_requires_consent_and_strong_password(client):
    assert client.post("/api/v1/auth/register", json={**REGISTER, "consent_privacy": False}).status_code == 422
    assert client.post("/api/v1/auth/register", json={**REGISTER, "password": "weakpass"}).status_code == 422


def test_login_and_me(client):
    client.post("/api/v1/auth/register", json=REGISTER)
    r = client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": PASSWORD})
    assert r.status_code == 200
    assert "refresh_token" in r.cookies
    token = r.json()["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200 and me.json()["email"] == "asha@example.com"


def test_me_requires_valid_token(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_wrong_password_and_unknown_email_look_identical(client):
    client.post("/api/v1/auth/register", json=REGISTER)
    a = client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": "Wrong1234"})
    b = client.post("/api/v1/auth/login", json={"email": "nobody@example.com", "password": "Wrong1234"})
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_account_locks_after_repeated_failures(client):
    client.post("/api/v1/auth/register", json=REGISTER)
    for _ in range(5):
        client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": "Wrong1234"})
    # Even the correct password is refused while locked.
    r = client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": PASSWORD})
    assert r.status_code == 429


def test_refresh_rotates_token_and_old_one_is_dead(client):
    client.post("/api/v1/auth/register", json=REGISTER)
    login = client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": PASSWORD})
    old_cookie = login.cookies["refresh_token"]

    r = client.post("/api/v1/auth/refresh")
    assert r.status_code == 200
    assert client.cookies["refresh_token"] != old_cookie

    client.cookies.set("refresh_token", old_cookie, path="/api/v1/auth")
    assert client.post("/api/v1/auth/refresh").status_code == 401  # reuse detected


def test_logout_revokes_session(client):
    client.post("/api/v1/auth/register", json=REGISTER)
    client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": PASSWORD})
    assert client.post("/api/v1/auth/logout").status_code == 204
    assert client.post("/api/v1/auth/refresh").status_code == 401


def test_change_password(client, login):
    client.post("/api/v1/auth/register", json=REGISTER)
    headers = login("asha@example.com")
    bad = client.post("/api/v1/auth/change-password", headers=headers,
                      json={"current_password": "Nope12345", "new_password": "NewStr0ngPass"})
    assert bad.status_code == 400
    ok = client.post("/api/v1/auth/change-password", headers=headers,
                     json={"current_password": PASSWORD, "new_password": "NewStr0ngPass"})
    assert ok.status_code == 204
    assert client.post("/api/v1/auth/login", json={"email": "asha@example.com", "password": "NewStr0ngPass"}).status_code == 200
