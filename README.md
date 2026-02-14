# Esports League MVP

FastAPI + PostgreSQL service where users can create leagues and join tournaments.

## Features
- Email/password auth + profile (`/auth/me`)
- League CRUD, join/leave, role management (owner/admin/mod/participant)
- Tournament CRUD in leagues (single-elimination bracket generation)
- Registration (participant/team) with auto or manual approval
- Match score submission and confirmation
- Minimal server-rendered UI pages

## Project structure
- `app/` API, models, schemas, business logic, templates/static
- `alembic/` DB migration config and revisions
- `scripts/seed_demo.py` seed data
- `tests/` unit tests
- `docker-compose.yml` local dev stack

## Environment variables
See `.env.example`:
- `DATABASE_URL`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `ENVIRONMENT`

## Local setup (Docker)
```bash
docker compose up --build
```
Then open:
- API docs: http://localhost:8000/docs
- UI: http://localhost:8000/

## Local setup (without Docker)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

## Run tests
```bash
pytest
```

## Seed demo data
```bash
python scripts/seed_demo.py
```

## Notes
- OTP auth is out of this MVP implementation; password auth is implemented per requirement (OTP **or** password).
- Non-goals excluded: payments, streaming integration, anti-cheat, multi-game account linking.
