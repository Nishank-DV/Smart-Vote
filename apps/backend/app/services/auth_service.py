from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.security import create_access_token, verify_password


class AuthService:
    @staticmethod
    def login(db: Session, payload: LoginRequest) -> TokenResponse:
        user = db.query(User).filter(User.email == payload.email.lower().strip()).first()

        if user is None or not user.is_active or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")

        token, expires_in = create_access_token(subject=user.id, role=user.role.value)
        return TokenResponse(access_token=token, expires_in=expires_in)
