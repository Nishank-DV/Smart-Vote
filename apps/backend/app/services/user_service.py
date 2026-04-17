from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.roles import UserRole
from app.models.user import User
from app.schemas.user import UserCreateByAdmin
from app.services.security import hash_password


class UserService:
    @staticmethod
    def create_user(db: Session, payload: UserCreateByAdmin) -> User:
        existing = db.query(User).filter(User.email == payload.email.lower().strip()).first()
        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this email already exists.")

        user = User(
            full_name=payload.full_name.strip(),
            email=payload.email.lower().strip(),
            hashed_password=hash_password(payload.password),
            role=payload.role,
            is_active=payload.is_active,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def list_users(db: Session, role: UserRole | None = None, only_active: bool | None = None) -> list[User]:
        query = db.query(User)
        if role is not None:
            query = query.filter(User.role == role)
        if only_active is not None:
            query = query.filter(User.is_active.is_(only_active))
        return query.order_by(User.created_at.desc()).all()

    @staticmethod
    def list_eligible_voters(db: Session) -> list[User]:
        return (
            db.query(User)
            .filter(User.role == UserRole.VOTER)
            .filter(User.is_active.is_(True))
            .order_by(User.created_at.desc())
            .all()
        )
