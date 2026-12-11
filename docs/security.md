# Security notes (Phase 1)

Implemented: bcrypt hashing, short-lived JWT, rotating httpOnly refresh cookie with reuse detection,
account lockout, uniform login errors (no user enumeration), RBAC, hospital isolation,
audit log for auth + user changes, consent record at registration, strict CORS, API docs disabled in production,
refuses to start in production with the default JWT secret.

Not yet done (later phases): encryption at rest for clinical text, secure file uploads,
rate limiting at the proxy, backups, retention policy jobs, HTTPS termination config.

**This software has not been reviewed for legal or regulatory compliance (e.g. India's DPDP Act,
ABDM). Get that validated by a qualified professional before handling real patient data.**
