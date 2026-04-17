#!/usr/bin/env bash
set -euo pipefail

cd apps/backend

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created apps/backend/.env from .env.example"
fi

if [ ! -d .venv ]; then
  python -m venv .venv
fi

./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements-dev.txt
./.venv/bin/python -m scripts.prepare_db
./.venv/bin/python -m scripts.seed_demo

echo "Backend setup complete."
echo "Start server with: cd apps/backend && ./.venv/bin/python -m uvicorn app.main:app --reload"
