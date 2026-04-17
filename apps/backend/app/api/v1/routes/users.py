from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.roles import UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreateByAdmin, UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserRead, summary="Create user (admin only)")
def create_user(
    payload: UserCreateByAdmin,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> UserRead:
    user = UserService.create_user(db=db, payload=payload)
    return UserRead.model_validate(user)


@router.get("", response_model=list[UserRead], summary="List users (admin only)")
def list_users(
    db: Session = Depends(get_db),
    role: UserRole | None = Query(default=None),
    only_active: bool | None = Query(default=None),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> list[UserRead]:
    users = UserService.list_users(db=db, role=role, only_active=only_active)
    return [UserRead.model_validate(user) for user in users]


@router.get("/eligible-voters", response_model=list[UserRead], summary="List eligible voters (admin only)")
def eligible_voters(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> list[UserRead]:
    users = UserService.list_eligible_voters(db=db)
    return [UserRead.model_validate(user) for user in users]
