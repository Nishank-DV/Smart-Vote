# ChainVote Debug Fix Summary

## Root Cause

The login screen was surfacing a generic browser/network failure instead of an actionable auth error. In practice, the frontend was calling the backend at `http://localhost:8000/api/v1`, but when the API was unreachable or blocked by environment/CORS/startup issues, the UI only showed the default fetch failure. There was no login-page backend reachability probe, and the API client did not classify network errors separately.

## Files Changed

- `apps/frontend/src/lib/api.ts`
- `apps/frontend/src/pages/LoginPage.tsx`
- `apps/frontend/src/auth/AuthContext.tsx`
- `apps/frontend/src/types/api.ts`
- `apps/frontend/tests/login-page.test.tsx`
- `apps/backend/app/main.py`
- `README.md`

## Other Issues Found

- Backend startup logs did not explicitly show CORS origins or database connection status.
- The login page did not warn the user when the backend API was unreachable.
- Session bootstrap cleared auth state even when the backend was temporarily unreachable.
- The README did not clearly explain how to confirm backend reachability before attempting login.

## Fixes Applied

- Added a typed `ApiError` in the frontend API client.
- Converted network failures into an actionable backend-unreachable message.
- Added a login-page health probe against `/api/v1/health`.
- Added a visible backend reachability banner on the login page.
- Preserved stored auth tokens when bootstrap fails due to a temporary backend network issue.
- Added backend startup logs for CORS configuration and database connectivity.
- Added a fail-fast database connectivity check during backend startup.
- Added a frontend regression test for the login-page backend reachability warning.
- Updated the README with a clear backend reachability check and login troubleshooting note.

## Final Verification Checklist

- Backend health endpoint returns `ok`.
- Backend startup logs include CORS origins and database connectivity status.
- Login page shows a backend reachability warning when the API is unavailable.
- Successful login still works for seeded admin, voter, and auditor accounts.
- Invalid credentials still show a useful message.
- Protected routes still redirect correctly after login.
- Frontend build succeeds.
- Frontend tests pass.
- Backend tests pass.
