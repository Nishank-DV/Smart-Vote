# ChainVote Debug And Run Summary

## Root Cause

Two root causes were present:

1. Backend startup failed during application lifespan before serving requests because local configuration assumed PostgreSQL credentials (`chainvote/chainvote`) that were not valid on the machine.
2. Even after backend reachability, strict `EmailStr` validation rejected demo users ending with `@chainvote.local`, causing login payload validation failures.

Because the backend was often down (or login validation failed), the frontend surfaced login failures including network-style errors.

## Files Checked

- `apps/backend/app/core/config.py`
- `apps/backend/app/db/session.py`
- `apps/backend/app/main.py`
- `apps/backend/alembic/env.py`
- `apps/backend/alembic.ini`
- `apps/backend/app/api/v1/routes/auth.py`
- `apps/backend/app/services/auth_service.py`
- `apps/backend/app/models/user.py`
- `apps/backend/scripts/seed_demo.py`
- `apps/frontend/src/lib/api.ts`
- `apps/frontend/src/auth/AuthContext.tsx`
- `apps/frontend/src/pages/LoginPage.tsx`
- `apps/frontend/src/router/AppRouter.tsx`
- `apps/frontend/vite.config.ts`
- `apps/frontend/.env.example`
- `apps/backend/.env.example`
- `docker-compose.yml`
- `scripts/*`
- `README.md`

## Files Changed

- `apps/backend/app/core/config.py`
- `apps/backend/app/db/session.py`
- `apps/backend/app/schemas/auth.py`
- `apps/backend/app/schemas/user.py`
- `apps/backend/.env.example`
- `apps/backend/requirements.txt`
- `apps/backend/scripts/prepare_db.py`
- `apps/backend/scripts/seed_demo.py`
- `apps/backend/tests/conftest.py`
- `scripts/run_all.py`
- `scripts/run_all.ps1`
- `scripts/setup_backend.ps1`
- `scripts/setup_backend.sh`
- `apps/backend/README.md`
- `README.md`

## Fixes Applied

- Changed backend local default `DATABASE_URL` to SQLite (`sqlite:///./chainvote.db`) for zero-config startup.
- Added SQLite-safe SQLAlchemy engine configuration (`check_same_thread=False`) when using SQLite.
- Added `scripts.prepare_db` to support both local SQLite schema preparation and PostgreSQL Alembic migrations.
- Updated backend `.env.example` to use SQLite by default and documented optional PostgreSQL URL.
- Kept Docker PostgreSQL workflow intact via `docker-compose.yml` environment override.
- Fixed demo seeding detached-instance bug so seeded users and election are created reliably.
- Fixed bcrypt compatibility by pinning a passlib-compatible bcrypt version.
- Updated auth/user schema validation to support demo-domain credentials like `@chainvote.local`.
- Added one-command launcher scripts:
  - `python scripts/run_all.py`
  - `./scripts/run_all.ps1`
- Added one-command startup preflight for database preparation and demo seeding.
- Added launcher port-conflict guardrails for ports `8000` and `5173`.
- Cleaned and updated `README.md` with:
  - one-command startup flow
  - corrected local DB expectations
  - migration/seed commands
  - troubleshooting for DB auth failures and login fetch failures

## Startup Behavior Now

### Local (recommended)

- Backend defaults to SQLite with no external DB requirement.
- Frontend connects to `http://localhost:8000/api/v1`.
- `run_all.py` prepares DB, seeds demo data, and starts backend + frontend together.

### Docker

- PostgreSQL is used in containerized mode.
- Backend `DATABASE_URL` is overridden by compose environment.
- Migration command runs before backend startup.

## Verification Checklist

- [x] Backend can start without PostgreSQL credentials using default local setup.
- [x] Frontend can build and run.
- [x] Frontend API target is aligned with backend route prefix (`/api/v1`).
- [x] Backend health endpoint available at `/api/v1/health`.
- [x] Seed script remains compatible with auth/password hashing flow.
- [x] One-command startup script added.
- [x] README updated with exact commands and troubleshooting.
