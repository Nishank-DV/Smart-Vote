# ChainVote Phase 2 Summary

## What Was Implemented

### Authentication and Authorization

- JWT-based login endpoint and token issuance.
- Current-user endpoint for protected identity retrieval.
- Password hashing with bcrypt (passlib).
- Reusable token validation and role-based dependency guards.
- Role-enforced APIs for voter, admin, and auditor.

### User Lifecycle Foundations

- User model expanded with `hashed_password` and `is_active`.
- Admin APIs to create and list users.
- Eligible voter listing endpoint for election setup workflows.
- Sensitive fields (password hash) excluded from response schemas.

### Election and Candidate Management

- Election model and lifecycle states: `draft`, `active`, `closed`.
- Candidate model linked to elections.
- Admin APIs for election create/update/list/detail.
- Admin lifecycle actions: activate and close elections.
- Candidate APIs for add/update/delete/list.
- Domain validations:
  - at least two candidates before activation
  - valid start/end schedule for activation
  - closed election modification restrictions

### Voting Restriction Foundation

- Vote model with one-voter-one-vote DB uniqueness (`election_id`, `voter_id`).
- Service-layer enforcement for:
  - active voter role and active account
  - election status must be active
  - candidate must belong to election
  - duplicate vote prevention with clear conflict response
- Placeholder ledger fields added for Phase 3 (`previous_hash`, `current_hash`).

### Auditor Foundations

- Protected auditor routes for overview and participation metadata.
- Read-only metrics without exposing sensitive vote identity content.
- Frontend integrity panel placeholder retained for Phase 3 cryptographic verification.

### Frontend Product Flows

- Functional login page integrated with backend auth.
- Token persistence and auth context.
- Route-level role protection and role-based redirects.
- Logout support in navbar and dashboard shell.
- Admin dashboard with user/election/candidate workflows.
- Voter dashboard with active election feed and vote submission flow.
- Auditor dashboard with participation overview and trust-oriented metadata view.

### Migration, Seed, and Testing

- Phase 2 Alembic migration for schema changes and new tables.
- Seed script for demo users and a sample active election with options.
- Backend tests for login, protected route, RBAC, election creation, and duplicate vote prevention.

## Key Design Choices

- Kept Phase 1 monorepo and modular backend architecture unchanged.
- Implemented authorization via dependency injection to avoid route duplication.
- Put critical business validations in services, not UI.
- Combined DB constraints and service checks for vote integrity controls.
- Preserved frontend design language while making dashboards operational.

## Known Limitations

- Vote hash-chain generation/verification is intentionally deferred to Phase 3.
- Token lifecycle is access-token-only (no refresh flow enforcement yet).
- Auditor reports are metadata-focused and do not include export pipelines.
- Frontend tests remain minimal; current emphasis is workflow integration readiness.

## What Remains for Phase 3

- Implement cryptographic chaining (`previous_hash` and `current_hash` population).
- Add ledger verification endpoints and anomaly detection surfaces.
- Provide voter receipt/proof metadata tied to chain verification.
- Expand auditor tooling with deeper integrity diagnostics and report exports.
- Increase automated integration tests for cross-role end-to-end scenarios.
