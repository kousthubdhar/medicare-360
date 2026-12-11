# Deployment (placeholder)

Full production Docker + reverse proxy + HTTPS guide is delivered in Phase 6.
Minimum rules already in force: set `ENVIRONMENT=production`, a random `JWT_SECRET_KEY`,
`COOKIE_SECURE=true`, a managed PostgreSQL with backups, and serve everything over HTTPS.
