# ChainVote Architecture (Phase 4)

## System Vision

ChainVote is designed to reduce trust gaps in electronic voting by combining user-centric workflows with tamper-evident data design. The long-term system will store each vote as part of a cryptographic chain so unauthorized edits become detectable.

Phase 4 adds live tally/turnout analytics, privacy-safe report generation/export, receipt verification hardening, and closed-election result snapshots.

## Key Actors

- **Voter**: participates in elections and will later receive vote receipts and status visibility.
- **Admin**: creates and controls election lifecycle, monitors system operations.
- **Auditor**: verifies ledger continuity, investigates anomalies, and produces trust reports.

## Architecture Overview

```text
React (Vite + TS + Tailwind)
      |
      | HTTP / JSON
      v
FastAPI (versioned API: /api/v1)
      |
      | SQLAlchemy ORM
      v
PostgreSQL (ledger-ready schema foundation)
```

## Authentication Flow

1. User submits credentials at `/api/v1/auth/login`.
2. Backend validates user status and password hash (bcrypt via passlib).
3. JWT access token is returned to client.
4. Frontend stores token for demo workflow and requests `/api/v1/auth/me`.
5. Protected routes enforce identity and role checks through dependency guards.

## Role-Based Access Model

- **Admin**: user management, election lifecycle control, candidate management.
- **Voter**: view active elections, cast one vote per election.
- **Auditor**: read-only election and participation metadata.

Route enforcement is centralized with reusable dependencies that verify token, active status, and required role(s).

## Election Lifecycle (Phase 2)

- `draft`: editable, candidates can be added or removed.
- `active`: voting enabled, requires valid schedule and at least two candidates.
- `closed`: voting stopped, modifications restricted.

Validation rules are implemented in the service layer, not only route handlers.

## Vote Restriction Logic (Phase 2)

- Only users with `voter` role and active accounts may vote.
- Votes allowed only for `active` elections.
- Selected option must belong to target election.
- One-voter-one-vote is enforced by:
      - service-level pre-check
      - database unique constraint on `(election_id, voter_id)`

Duplicate attempts return clear conflict responses without exposing sensitive internals.

## Cryptographic Ledger Model (Phase 3)

Votes are chained per election, not globally.

Each ledger node stores:

- `chain_index`
- `previous_hash`
- `current_hash`
- `transaction_hash` (voter receipt)
- `nonce`
- `anonymized_voter_ref`
- `is_chain_valid`

First node per election uses `CHAIN_GENESIS_PREVIOUS_HASH` (`GENESIS` by default).

`current_hash` is SHA-256 over a deterministic serialized payload containing at least election id, anonymized voter ref, selected option id, timestamp, previous hash, chain index, and nonce.

## Vote Lifecycle With Hash Chaining

1. Validate voter role, account activity, election state, candidate linkage, and duplicate vote constraint.
2. Lock election row and read latest chain tip safely.
3. Compute next chain metadata (`chain_index`, `previous_hash`, `nonce`).
4. Generate deterministic payload and derive `current_hash`.
5. Generate `transaction_hash` receipt.
6. Persist vote node atomically.

This workflow preserves one-voter-one-vote enforcement while ensuring chain continuity.

## Transaction Receipt Concept

Receipt hash (`transaction_hash`) is returned after vote submission.

- Voter can verify receipt presence later.
- Verification endpoint only reports existence/position/timestamp.
- Vote choice and voter identity remain hidden.

## Integrity Verification Engine

For each election chain, verifier checks:

- chain index continuity (no gaps/duplicates)
- `previous_hash` linkage correctness
- recomputed `current_hash` equality

Result includes:

- total nodes checked
- integrity status
- first corrupted index
- list of corrupted indices
- verification timestamp

## Tamper Detection and Demo Safety

Admin-only tamper simulation exists for controlled demonstrations.

- disabled in production or when demo flag is off
- modifies hash fields on targeted chain node
- subsequent verification detects corruption

This endpoint is intentionally constrained and documented as demo-only.

## Privacy-Preserving Audit Design

Auditor/admin ledger view is read-only and privacy-safe.

Exposed fields are limited to chain metadata (`chain_index`, timestamps, hashes, anonymized voter ref).

Raw voter identity and vote-choice disclosure beyond authorized domain logic are avoided.

## Frontend-Backend-Database Relationship

- Frontend routes and dashboard shells are role-oriented and ready to consume API modules.
- Backend exposes versioned route groups (`auth`, `elections`, `votes`, `audit`, `users`) with structured schema patterns.
- Database layer uses SQLAlchemy + Alembic, including reusable base mixins and initial users table migration.

## Why Cryptographic Chaining Matters

Traditional row-based vote storage can be silently altered if controls fail. ChainVote's planned approach links each vote entry with the previous vote's hash. If historical data changes, the derived hash sequence no longer matches, making tampering visible.

## Phase 4 Additions

- `GET /elections/{id}/results` provides live candidate tally with integrity summary.
- `GET /elections/{id}/analytics` provides turnout and participation trend data.
- `GET /audit/elections/{id}/report/preview` returns hashable report metadata for auditors.
- `GET /audit/elections/{id}/report/export` supports JSON and CSV artifacts.
- Election close operation freezes final result metadata on the election row for stable historical display.
- Receipt verification endpoint now applies lightweight rate throttling for abuse protection.

## Phase 5 Direction

Phase 5 will focus on production hardening (secrets strategy, observability, CI/CD, and deployment guardrails).
