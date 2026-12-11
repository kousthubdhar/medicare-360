"""Test setup: an in-memory SQLite DB per test, real FastAPI app, real auth flow."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.core.security import hash_password
from app.db.base import Base
from app.db.init_data import seed_roles
from app.main import app
from app.models import Hospital, Role, User
from app.models.enums import RoleName

PASSWORD = "Str0ngPass1"


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    session = Session()
    seed_roles(session)
    session.add_all([Hospital(name="Hospital A"), Hospital(name="Hospital B")])
    session.commit()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture()
def client(db_session):
    def _override():
        yield db_session

    app.dependency_overrides[get_db] = _override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def make_user(db_session):
    def _make(email: str, role: RoleName, hospital_id: int = 1, password: str = PASSWORD) -> User:
        role_row = db_session.query(Role).filter_by(name=role.value).one()
        user = User(hospital_id=hospital_id, role_id=role_row.id, email=email.lower(),
                    full_name=email.split("@")[0], password_hash=hash_password(password))
        db_session.add(user)
        db_session.commit()
        return user
    return _make


@pytest.fixture()
def login(client):
    def _login(email: str, password: str = PASSWORD) -> dict:
        r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        assert r.status_code == 200, r.text
        return {"Authorization": f"Bearer {r.json()['access_token']}"}
    return _login
