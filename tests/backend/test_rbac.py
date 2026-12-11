from app.core.permissions import role_has_permission
from app.models import AuditLog
from app.models.enums import RoleName

NEW_DOCTOR = {"full_name": "Dr. New", "email": "newdoc@example.com", "role": "doctor", "password": "Str0ngPass1"}


def test_owner_has_no_clinical_permissions():
    for perm in ("clinical:read", "clinical:write", "prescription:write", "labreport:review"):
        assert not role_has_permission(RoleName.OWNER, perm)
    assert role_has_permission(RoleName.OWNER, "analytics:read")
    assert role_has_permission(RoleName.DOCTOR, "clinical:read")
    assert not role_has_permission(RoleName.RECEPTIONIST, "clinical:read")
    assert not role_has_permission("not-a-role", "clinical:read")


def test_patient_cannot_manage_users(client, make_user, login):
    make_user("p@example.com", RoleName.PATIENT)
    h = login("p@example.com")
    assert client.get("/api/v1/users", headers=h).status_code == 403
    assert client.post("/api/v1/users", headers=h, json=NEW_DOCTOR).status_code == 403


def test_anonymous_cannot_manage_users(client):
    assert client.get("/api/v1/users").status_code == 401


def test_owner_creates_staff_and_it_is_audited(client, make_user, login, db_session):
    make_user("owner@example.com", RoleName.OWNER)
    h = login("owner@example.com")
    r = client.post("/api/v1/users", headers=h, json=NEW_DOCTOR)
    assert r.status_code == 201 and r.json()["role"] == "doctor"
    assert db_session.query(AuditLog).filter_by(action="user.create").count() == 1
    # the new doctor can log in
    assert login("newdoc@example.com")


def test_owner_cannot_create_patient_or_owner_via_staff_endpoint(client, make_user, login):
    make_user("owner@example.com", RoleName.OWNER)
    h = login("owner@example.com")
    for role in ("patient", "owner"):
        assert client.post("/api/v1/users", headers=h, json={**NEW_DOCTOR, "role": role}).status_code == 422


def test_hospital_isolation(client, make_user, login):
    make_user("ownerA@example.com", RoleName.OWNER, hospital_id=1)
    other = make_user("docB@example.com", RoleName.DOCTOR, hospital_id=2)
    h = login("ownerA@example.com")
    emails = [u["email"] for u in client.get("/api/v1/users", headers=h).json()]
    assert "docB@example.com" not in emails
    assert client.patch(f"/api/v1/users/{other.id}/active", headers=h, json={"is_active": False}).status_code == 404


def test_deactivated_user_cannot_log_in_or_use_token(client, make_user, login):
    make_user("owner@example.com", RoleName.OWNER)
    doc = make_user("doc@example.com", RoleName.DOCTOR)
    doc_headers = login("doc@example.com")
    h = login("owner@example.com")
    assert client.patch(f"/api/v1/users/{doc.id}/active", headers=h, json={"is_active": False}).status_code == 200
    assert client.get("/api/v1/auth/me", headers=doc_headers).status_code == 401
    assert client.post("/api/v1/auth/login", json={"email": "doc@example.com", "password": "Str0ngPass1"}).status_code == 401


def test_owner_cannot_deactivate_self(client, make_user, login):
    owner = make_user("owner@example.com", RoleName.OWNER)
    h = login("owner@example.com")
    assert client.patch(f"/api/v1/users/{owner.id}/active", headers=h, json={"is_active": False}).status_code == 400
