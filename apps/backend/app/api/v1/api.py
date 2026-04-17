from fastapi import APIRouter

from app.api.v1.routes import audit, auth, elections, health, users, votes

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(elections.router)
api_router.include_router(votes.router)
api_router.include_router(audit.router)
api_router.include_router(users.router)
