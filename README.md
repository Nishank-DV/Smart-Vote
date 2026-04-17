# ChainVote

ChainVote is a secure digital voting platform that combines role-based access, election lifecycle management, a SHA-256 chained vote ledger, receipt verification, and privacy-safe audit reporting.

## Problem Statement

Traditional e-voting systems often require users to trust a central database without transparent proof that ballot history has remained unchanged. That makes it difficult to detect tampering, verify integrity, or present trustworthy results during audits.

## Proposed Solution

ChainVote stores each vote as part of a per-election cryptographic ledger. Every vote is linked to the previous ledger entry, receipt hashes can be verified later, auditors can inspect a privacy-safe chain, and admins can review live tally and integrity views.

## Key Features

- JWT authentication with role-based access control
- Election lifecycle management: draft, active, closed
- One-voter-one-vote enforcement
- SHA-256 chained vote ledger
- Transaction receipt verification
- Live tally and turnout analytics
- Privacy-safe audit ledger explorer
- Audit report preview and JSON/CSV export
- Demo-only tamper simulation for integrity demos
- Responsive role-specific dashboards

## Roles

### Voter

- View active elections
- Cast one vote per election
- Receive a transaction receipt hash
- Verify the receipt later on a dedicated page

### Admin

- Create and manage elections
- Add and update candidates
- Activate and close elections
- View live tallies and integrity status
- Export audit reports
- Run demo tamper simulations in safe environments

### Auditor

- Inspect election participation metadata
- Verify ledger integrity
- Explore privacy-safe ledger entries
- Preview and export audit reports
- Review invalid nodes after verification

## Core Security Concepts

- One-voter-one-vote: enforced by service logic and database uniqueness constraints
- SHA-256 chained ledger: each vote references the previous hash to make tampering visible
- Tamper detection: verification recomputes the chain and highlights corrupted nodes
- Transaction receipt verification: voters can confirm the presence of a receipt without exposing their ballot
- Privacy-safe auditing: ledger views avoid ballot choice and voter identity disclosure

## Tech Stack

- Backend: FastAPI, SQLAlchemy, Alembic, Pydantic Settings, python-jose, passlib, psycopg
- Frontend: React, Vite, TypeScript, React Router, Tailwind CSS
- Database: PostgreSQL
- Testing: pytest, Vitest, React Testing Library
- DevOps: Docker, Docker Compose

## Project Structure

```text
voting/
  apps/
    backend/
      app/
      alembic/
      scripts/
      tests/
      requirements.txt
      requirements-dev.txt
    frontend/
      src/
      tests/
      package.json
  docs/
    architecture.md
    api-overview.md
    deployment.md
    roadmap.md
  scripts/
  docker-compose.yml
  PHASE_1_SUMMARY.md
  PHASE_2_SUMMARY.md
  PHASE_3_SUMMARY.md
  PHASE_4_SUMMARY.md
  PHASE_5_SUMMARY.md
```

## Setup Requirements

- Python 3.12+
- Node.js 20+
- PostgreSQL 16+
- Docker Desktop as an alternative to local database setup

## Environment Variables

### Root `.env`

The root `.env.example` includes shared Docker and local development variables such as database credentials, backend/frontend ports, and safe demo defaults.

### Backend `.env`

`apps/backend/.env` controls application runtime settings:

- `APP_ENV`
- `APP_VERSION`
- `DATABASE_URL`
- `CORS_ORIGINS`
- `JWT_SECRET_KEY`
- `JWT_ALGORITHM`
- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`
- `JWT_REFRESH_TOKEN_EXPIRE_MINUTES`
- `LOGIN_RATE_LIMIT_PER_MIN`
- `RECEIPT_VERIFY_RATE_LIMIT_PER_MIN`
- `CHAIN_GENESIS_PREVIOUS_HASH`
- `RECEIPT_SECRET_KEY`
- `DEMO_TAMPER_ENABLED`

### Frontend `.env`

`apps/frontend/.env` controls the API endpoint used by the browser app:

- `VITE_API_BASE_URL`

## Exact Local Run Commands

### One-command startup (recommended)

```bash
python scripts/run_all.py
```

Windows PowerShell alternative:

```powershell
./scripts/run_all.ps1
```

This launcher starts backend and frontend together, creates missing app `.env` files from examples, and keeps both processes attached until you stop it.

### 1) Clone and prepare environment files

```bash
cp .env.example .env
cp apps/backend/.env.example apps/backend/.env
cp apps/frontend/.env.example apps/frontend/.env
```

### 2) Backend setup

```bash
cd apps/backend
python -m venv .venv
./.venv/Scripts/activate
pip install -r requirements-dev.txt
python -m scripts.prepare_db
python -m scripts.seed_demo
```

By default local backend setup uses SQLite (`DATABASE_URL=sqlite:///./chainvote.db`) so you can run without configuring PostgreSQL first.

If you want local PostgreSQL instead, update `apps/backend/.env` with your working credentials and host.
In PostgreSQL mode, `python -m scripts.prepare_db` automatically runs Alembic migrations.

### 3) Start backend

```bash
cd apps/backend
./.venv/Scripts/activate
uvicorn app.main:app --reload
```

Backend health and docs:

- `http://localhost:8000/api/v1/health`
- `http://localhost:8000/api/v1/docs`

If the login page reports that the backend is unreachable, verify the health endpoint above first. The default frontend API URL is `http://localhost:8000/api/v1` unless you override `VITE_API_BASE_URL`.

### 4) Frontend setup

```bash
cd apps/frontend
npm install
```

### 5) Start frontend

```bash
cd apps/frontend
npm run dev
```

Frontend URL:

- `http://localhost:5173`

## Exact Docker Run Commands

```bash
docker compose up --build
```

Docker exposes:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- Backend health: `http://localhost:8000/api/v1/health`

## Troubleshooting

### PostgreSQL authentication failed for user `chainvote`

- Cause: local PostgreSQL credentials do not match `DATABASE_URL`.
- Fastest fix for local demo: use the default SQLite backend URL from `apps/backend/.env.example`.
- PostgreSQL fix: set a valid PostgreSQL URL in `apps/backend/.env`, then rerun:

```bash
cd apps/backend
python -m scripts.prepare_db
python -m scripts.seed_demo
```

### Login page shows `Failed to fetch` or backend unreachable

- Confirm backend is running and health endpoint responds: `http://localhost:8000/api/v1/health`
- Confirm frontend API URL in `apps/frontend/.env`:
  - `VITE_API_BASE_URL=http://localhost:8000/api/v1`
- Restart frontend after `.env` changes.

### Missing environment files

- Run one-command launcher (`python scripts/run_all.py`) or copy manually:

```bash
cp apps/backend/.env.example apps/backend/.env
cp apps/frontend/.env.example apps/frontend/.env
```

### Migrations not applied

```bash
cd apps/backend
python -m scripts.prepare_db
python -m scripts.seed_demo
```

## Test Commands

### Backend

```bash
cd apps/backend
pytest -q
```

### Frontend

```bash
cd apps/frontend
npm test
```

### Frontend production build

```bash
cd apps/frontend
npm run build
```

## Demo Seed Data

Run the backend seed script after migrations:

```bash
cd apps/backend
python -m scripts.seed_demo
```

Demo accounts:

- `admin@chainvote.local`
- `auditor@chainvote.local`
- `voter1@chainvote.local`
- `voter2@chainvote.local`
- `voter3@chainvote.local`

Default password:

- `Password@123`

## Demo Flow

1. Log in as admin.
2. Create an election or use the seeded election.
3. Add candidates if needed.
4. Activate the election.
5. Log in as a voter and cast a vote.
6. Save the receipt hash shown after voting.
7. Verify the receipt on the voter receipt verification page.
8. Log in as admin or auditor and run chain verification.
9. Review live results, analytics, and report exports.
10. Optionally use tamper simulation in demo mode to show detection.

## Feature Summary by Phase

### Phase 1

- Monorepo scaffolding
- FastAPI backend and React frontend baseline
- Docker setup and initial docs

### Phase 2

- Authentication and RBAC
- Election lifecycle management
- Candidate management
- One-voter-one-vote enforcement
- Seeder and backend workflow tests

### Phase 3

- SHA-256 vote chaining
- Receipt generation and verification
- Ledger integrity verification
- Privacy-safe auditor ledger views
- Tamper simulation demo flow

### Phase 4

- Live results and turnout analytics
- Audit report preview and export
- Closed-election result freezing
- Improved admin and auditor dashboards
- Dedicated voter receipt verification page

### Phase 5

- Dependency cleanup and split runtime/dev requirements
- Config and rate-limit hardening
- Docker startup migration flow and health checks
- Frontend auth/session reliability improvements
- Backend and frontend test expansion
- Deployment and API documentation completion

## Screenshots

Suggested screenshots to add for submission:

- Landing page hero section
- Admin dashboard live tally and report panel
- Voter vote confirmation and receipt page
- Auditor ledger explorer and integrity status
- Exported audit report preview

## Known Limitations

- Demo tamper simulation is intentionally restricted to non-production environments.
- Receipt verification throttling is in-memory and best suited to single-instance demo usage.
- Browser local storage is used for token persistence for simplicity.
- The project is designed for academic/demo use, not production elections.

## Future Scope

- Redis-backed rate limiting
- HttpOnly cookie session support
- Stronger production secrets management
- Observability with metrics and traces
- Cloud deployment profiles and CI/CD automation
- Broader end-to-end testing coverage

## License / Usage Note

This project is provided for educational, demo, and portfolio use. Adapt it to your organization’s security and deployment requirements before any real-world use.
