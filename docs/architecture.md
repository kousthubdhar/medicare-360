# Architecture

```
 Browser (React + TS + Tailwind)
        │  /api/*  (Vite proxy in dev, reverse proxy in prod)
        ▼
 FastAPI  ──►  PostgreSQL (SQLAlchemy + Alembic)
        │
        └──►  Redis  ──►  Worker (notifications, Phase 4)
```

## Layers (backend/app)
| Folder | Responsibility |
|---|---|
| `api/v1/*` | HTTP endpoints only: parse input, call services, return output |
| `schemas/` | Pydantic request/response models (validation) |
| `models/` | SQLAlchemy tables |
| `services/` | Business logic reused by endpoints (audit, later billing, notifications) |
| `core/` | Settings, password/token security, RBAC permission map |

## Key decisions
- **Multi-hospital from day 1:** every business table carries `hospital_id`; every query is filtered by the caller's hospital.
- **Auth:** 15-min JWT access token (kept in JS memory) + 7-day rotating refresh token (httpOnly cookie, stored hashed in `refresh_tokens`). Reuse of a revoked refresh token revokes all that user's sessions.
- **RBAC:** roles in DB, permissions in `core/permissions.py`. Endpoints use `require_permission("...")`. The owner has *no* `clinical:*` permission.
- **Money:** `NUMERIC(12,2)`, never float. Definitions of gross billing / collections / pending / refunds / net balance are in `models/billing.py`.
- **Statuses:** VARCHAR + CHECK constraints instead of PG enums (simpler migrations).
- **Audit:** `services/audit.log_event()` inside the same transaction as the change.

## Phase 1 API
| Method | Path | Who | Purpose |
|---|---|---|---|
| POST | /api/v1/auth/register | public | Patient self-registration (+ consent record) |
| POST | /api/v1/auth/login | public | Returns access token, sets refresh cookie |
| POST | /api/v1/auth/refresh | cookie | Rotate refresh token |
| POST | /api/v1/auth/logout | cookie | Revoke session |
| GET | /api/v1/auth/me | any user | Current user |
| POST | /api/v1/auth/change-password | any user | Also signs out other sessions |
| GET/POST | /api/v1/users | owner | List / create staff accounts |
| PATCH | /api/v1/users/{id}/active | owner | Activate / deactivate |
| GET | /health | public | Liveness + DB check |

## Planned API (later phases)
- **P2** `/patients/me`, `/dependents`, `/doctors`, `/departments`, `/doctors/{id}/availability`, `/appointments`, `/consultations`, `/prescriptions`
- **P3** `/reception/checkin`, `/queue`, `/invoices`, `/payments`, `/refunds`
- **P4** `/follow-ups`, `/notifications`, `/analytics/daily|monthly`, `/reports/export`, `/expenses`, `/audit-logs`
- **P5** `/pharmacy/*`, `/lab/*`, `/staff`, `/attendance`, `/leaves` (adds attendance + leave tables)
- **P6** tests, security review, production Docker, deployment

## Build phases
1. Architecture, schema, auth, RBAC  ← **this delivery**
2. Patient, doctor, appointment modules
3. Reception, OPD tokens, billing/payments
4. Follow-up notifications, owner analytics
5. Pharmacy, laboratory, staff management
6. Testing, security hardening, deployment
