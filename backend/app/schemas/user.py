from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.enums import RoleName
from app.schemas.auth import validate_password_strength

# Roles an owner may create. Patients self-register; owners are created by the platform team.
STAFF_ROLES = {RoleName.DOCTOR, RoleName.RECEPTIONIST, RoleName.PHARMACIST, RoleName.LAB_STAFF}


class StaffCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: Optional[str] = Field(default=None, max_length=20, pattern=r"^[0-9+\-\s]{7,20}$")
    role: RoleName
    password: str  # temporary password, shared with the staff member out-of-band

    @field_validator("role")
    @classmethod
    def _staff_only(cls, v: RoleName) -> RoleName:
        if v not in STAFF_ROLES:
            raise ValueError(f"Role must be one of: {', '.join(r.value for r in sorted(STAFF_ROLES, key=lambda r: r.value))}")
        return v

    @field_validator("password")
    @classmethod
    def _strong(cls, v: str) -> str:
        return validate_password_strength(v)


class ActiveUpdate(BaseModel):
    is_active: bool
