# Deployment Guide

## Local Docker Deployment

### Prerequisites

- Docker Desktop or Docker Engine with Compose support
- A populated `.env` file in the repository root
- Backend and frontend `.env` files copied from their examples

### Run

```bash
docker compose up --build
```

### Services

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- Backend health: `http://localhost:8000/api/v1/health`

### Migrations

The backend container runs `alembic upgrade head` before starting the API server. If you need to apply migrations manually:

```bash
cd apps/backend
alembic upgrade head
```

## Local Non-Docker Deployment

### Backend

```bash
cd apps/backend
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements-dev.txt
alembic upgrade head
python scripts/seed_demo.py
uvicorn app.main:app --reload
```

### Frontend

```bash
cd apps/frontend
npm install
npm run dev
```

## Production Notes

- Set `APP_ENV=production`.
- Set `DEBUG=false`.
- Set `DEMO_TAMPER_ENABLED=false`.
- Provide strong values for `JWT_SECRET_KEY` and `RECEIPT_SECRET_KEY`.
- Restrict `CORS_ORIGINS` to the exact frontend origins you intend to serve.
- Use managed PostgreSQL or a production-grade database with backups.
- Run migrations during release deployment before bringing traffic to the backend.

## Operational Limitations

- Receipt verification is privacy-safe and rate-limited, but the current limiter is in-memory and best suited to demo or single-instance deployments.
- Tamper simulation is intentionally disabled outside demo/development mode.
- JWTs are bearer tokens stored in browser local storage for demo simplicity; a production deployment should move to a stronger session model.
