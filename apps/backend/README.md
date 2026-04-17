# ChainVote Backend

FastAPI backend for ChainVote Phase 5, including authentication, elections, cryptographic vote chaining, live results, audit reporting, and demo-safe integrity workflows.

## Run locally

```bash
python -m venv .venv
./.venv/Scripts/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

## Migrations

```bash
python -m scripts.prepare_db
```

## Seed demo data

```bash
python -m scripts.seed_demo
```

Demo users:

- admin@chainvote.local
- auditor@chainvote.local
- voter1@chainvote.local
- voter2@chainvote.local
- voter3@chainvote.local

Default password: `Password@123`

## Phase 5 endpoints

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `GET /api/v1/health`
- `POST /api/v1/votes`
- `POST /api/v1/votes/receipts/verify`
- `GET /api/v1/elections/{election_id}/results`
- `GET /api/v1/elections/{election_id}/analytics`
- `POST /api/v1/audit/elections/{election_id}/verify-chain`
- `GET /api/v1/audit/elections/{election_id}/ledger`
- `GET /api/v1/audit/elections/{election_id}/report/preview`
- `GET /api/v1/audit/elections/{election_id}/report/export?format=json|csv`
- `POST /api/v1/audit/elections/{election_id}/tamper` (demo/admin only)

## Test command

```bash
pytest -q
```
