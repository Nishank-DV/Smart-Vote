# Docker Notes

Container definitions are kept in the root `docker-compose.yml` and the app-level Dockerfiles:

- `apps/backend/Dockerfile`
- `apps/frontend/Dockerfile`

## Run

```bash
docker compose up --build
```

The backend runs migrations before starting the API and exposes a health check at `/api/v1/health`.

## Notes

- The compose file is optimized for local and demo use.
- Production deployments should replace the in-memory throttles and demo flags with externalized services and stricter secrets management.
