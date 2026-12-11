"""Role-based access control (RBAC) with least-privilege permissions.

Roles are stored in the DB (table `roles`); what each role may do lives here, in code,
so it is reviewed in pull requests and covered by tests.

NOTE: `owner` intentionally has NO `clinical:*` permissions. Hospital owners see business
analytics, never diagnoses or consultation notes.
"""
from app.models.enums import RoleName

ROLE_PERMISSIONS: dict[RoleName, frozenset[str]] = {
    RoleName.PATIENT: frozenset({
        "self:profile", "self:appointments", "self:records", "self:billing",
        "self:notifications", "self:consents", "self:dependents",
    }),
    RoleName.DOCTOR: frozenset({
        "doctor:profile", "doctor:schedule", "appointment:manage_own", "patient:search",
        "clinical:read", "clinical:write", "prescription:write",
        "labtest:request", "labreport:review", "followup:schedule",
    }),
    RoleName.OWNER: frozenset({
        "users:manage", "staff:manage", "analytics:read", "billing:read_summary",
        "expense:manage", "reports:export", "audit:read", "hospital:manage",
    }),
    RoleName.RECEPTIONIST: frozenset({
        "patient:register", "patient:search", "appointment:manage", "checkin:manage",
        "queue:manage", "invoice:create", "payment:collect",
    }),
    RoleName.PHARMACIST: frozenset({
        "pharmacy:manage", "inventory:manage", "prescription:read", "pharmacy:sell",
    }),
    RoleName.LAB_STAFF: frozenset({
        "lab:manage", "labtest:read", "labreport:write", "sample:manage",
    }),
}


def role_has_permission(role: RoleName | str, permission: str) -> bool:
    try:
        role = RoleName(role)
    except ValueError:
        return False
    return permission in ROLE_PERMISSIONS.get(role, frozenset())
