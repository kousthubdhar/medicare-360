"""Audit trail helper. Call it inside the same DB transaction as the change it records."""
from typing import Optional

from fastapi import Request
from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def client_ip(request: Optional[Request]) -> Optional[str]:
    return request.client.host if request and request.client else None


def log_event(
    db: Session,
    *,
    action: str,
    request: Optional[Request] = None,
    user_id: Optional[int] = None,
    hospital_id: Optional[int] = None,
    entity_type: Optional[str] = None,
    entity_id: Optional[int] = None,
    details: Optional[dict] = None,
) -> None:
    # Never put passwords, tokens or clinical text into `details`.
    db.add(AuditLog(
        action=action, user_id=user_id, hospital_id=hospital_id, entity_type=entity_type,
        entity_id=entity_id, ip_address=client_ip(request), details=details,
    ))
