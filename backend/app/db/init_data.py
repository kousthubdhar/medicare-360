"""Reference data that must exist in every environment."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.auth import Role
from app.models.enums import RoleName

ROLE_DESCRIPTIONS = {
    RoleName.PATIENT: "Patient using the patient portal",
    RoleName.DOCTOR: "Doctor / clinician",
    RoleName.OWNER: "Hospital owner / administrator (business view, no clinical data)",
    RoleName.RECEPTIONIST: "Front-desk receptionist",
    RoleName.PHARMACIST: "Pharmacy staff",
    RoleName.LAB_STAFF: "Laboratory staff",
}


def seed_roles(db: Session) -> None:
    existing = set(db.scalars(select(Role.name)))
    for role, desc in ROLE_DESCRIPTIONS.items():
        if role.value not in existing:
            db.add(Role(name=role.value, description=desc))
    db.commit()
