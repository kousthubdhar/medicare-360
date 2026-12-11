# database/

PostgreSQL schema notes. The schema itself is defined in code (SQLAlchemy models in
`backend/app/models/`) and applied with Alembic migrations (`backend/alembic/versions/`).
See `docs/database.md` for tables, relationships and design rules.

Dev seed data: `python backend/seed_dev.py` (creates a demo hospital + one account per role).
