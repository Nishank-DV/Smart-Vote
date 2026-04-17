from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import CurrentUserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

_login_rate_window = timedelta(minutes=1)
_login_attempts: dict[str, list[datetime]] = {}


@router.post("/login", response_model=TokenResponse, summary="Authenticate and get access token")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    client_id = request.client.host if request.client else "unknown"
    now = datetime.now(timezone.utc)
    attempts = _login_attempts.get(client_id, [])
    attempts = [stamp for stamp in attempts if now - stamp <= _login_rate_window]

    if len(attempts) >= settings.LOGIN_RATE_LIMIT_PER_MIN:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Please retry shortly.",
        )

    try:
        token = AuthService.login(db=db, payload=payload)
    except HTTPException as exc:
        if exc.status_code == status.HTTP_401_UNAUTHORIZED:
            attempts.append(now)
            _login_attempts[client_id] = attempts
        raise

    # Successful login resets failed-attempt counter for the source client.
    _login_attempts.pop(client_id, None)
    return token


@router.get("/me", response_model=CurrentUserResponse, summary="Get current authenticated user")
def me(current_user: User = Depends(get_current_user)) -> CurrentUserResponse:
    return CurrentUserResponse.model_validate(current_user)
