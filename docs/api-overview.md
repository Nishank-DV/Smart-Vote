# API Overview

ChainVote exposes a versioned REST API under `/api/v1`.

## Authentication

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

## Health

- `GET /api/v1/health`

## Elections

- `POST /api/v1/elections`
- `GET /api/v1/elections`
- `GET /api/v1/elections/{election_id}`
- `PATCH /api/v1/elections/{election_id}`
- `POST /api/v1/elections/{election_id}/activate`
- `POST /api/v1/elections/{election_id}/close`
- `GET /api/v1/elections/{election_id}/candidates`
- `POST /api/v1/elections/{election_id}/candidates`
- `PATCH /api/v1/elections/{election_id}/candidates/{candidate_id}`
- `DELETE /api/v1/elections/{election_id}/candidates/{candidate_id}`
- `GET /api/v1/elections/{election_id}/results`
- `GET /api/v1/elections/{election_id}/analytics`

## Votes

- `POST /api/v1/votes`
- `GET /api/v1/votes/my-elections`
- `POST /api/v1/votes/receipts/verify`

## Audit

- `GET /api/v1/audit/overview`
- `GET /api/v1/audit/participation`
- `GET /api/v1/audit/elections/{election_id}/ledger`
- `POST /api/v1/audit/elections/{election_id}/verify-chain`
- `POST /api/v1/audit/elections/{election_id}/tamper`
- `GET /api/v1/audit/elections/{election_id}/report/preview`
- `GET /api/v1/audit/elections/{election_id}/report/export?format=json|csv`

## Users

- `POST /api/v1/users`
- `GET /api/v1/users`
- `GET /api/v1/users/eligible-voters`

## Response Notes

- Error responses use structured `detail` messages from FastAPI.
- Audit and result endpoints intentionally avoid exposing voter identity or ballot choice beyond authorized roles.
- Receipt verification only confirms ledger presence of a receipt hash.
