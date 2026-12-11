# Medicare 360 — Hospital Management System

Multi-role hospital platform (patients, doctors, owners, reception, pharmacy, lab).
Stack: React + TypeScript + Tailwind · FastAPI · PostgreSQL · Redis · Docker.

**Status: Phase 1 of 6 complete** — architecture, database schema (28 tables), authentication, RBAC,
role-based frontend shell, staff account management. See `docs/architecture.md`.

## Quick start with Docker (easiest)
```bash
cp .env.example .env
docker compose up --build
# in a second terminal, load demo accounts:
docker compose exec backend python seed_dev.py
```
Open http://localhost:5173 · API docs: http://localhost:8000/docs

## Run without Docker
Requirements: Python 3.12, Node 20, PostgreSQL 16.
```bash
# 1. database
createdb medicare360   # or create user/db matching DATABASE_URL in .env

# 2. backend
cp .env.example .env
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head          # creates all tables
python seed_dev.py            # demo hospital + one account per role
uvicorn app.main:app --reload # http://localhost:8000

# 3. frontend (new terminal)
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

## Demo accounts (development only) — password `Medicare@123`
| Role | Email |
|---|---|
| Owner | owner@medicare360-demo.com |
| Doctor | doctor@medicare360-demo.com |
| Receptionist | reception@medicare360-demo.com |
| Pharmacist | pharmacy@medicare360-demo.com |
| Lab staff | lab@medicare360-demo.com |
Patients: use **Create an account** on the login page.

## Tests
```bash
cd backend && pytest -v        # tests live in tests/backend/ (SQLite in-memory, no setup needed)
cd frontend && npm run build   # type-checks the frontend
```

## Layout
```
backend/        FastAPI app, models, migrations (alembic/), seed_dev.py
frontend/       React app (src/config/navigation.ts = per-role menus)
tests/backend/  pytest suites
notifications/  Phase 4 worker (placeholder)
database/       DB notes   docs/  architecture, database, security, deployment
```
