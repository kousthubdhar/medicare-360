from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.deps import get_db  # noqa: F401  (re-exported for tests)
from app.api.v1.router import api_router
from app.core.config import INSECURE_DEFAULT_SECRET, settings
from app.db.session import engine

if settings.environment == "production" and settings.jwt_secret_key == INSECURE_DEFAULT_SECRET:
    raise RuntimeError("JWT_SECRET_KEY must be set to a strong random value in production")

app = FastAPI(
    title=f"{settings.app_name} API", version="0.1.0",
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"], allow_headers=["Authorization", "Content-Type"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
def health():
    """Used by Docker / load balancers. Also checks the database connection."""
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok"}
