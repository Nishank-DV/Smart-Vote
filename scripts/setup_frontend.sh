#!/usr/bin/env bash
set -euo pipefail

cd apps/frontend

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created apps/frontend/.env from .env.example"
fi

npm install
echo "Frontend setup complete."
echo "Start app with: cd apps/frontend && npm run dev"
