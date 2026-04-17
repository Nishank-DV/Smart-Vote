from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.roles import UserRole


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime


class UserCreateByAdmin(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str
    password: str = Field(min_length=8, max_length=128)
    role: UserRole
    is_active: bool = True

    @field_validator("email")
    @classmethod
    def validate_email_like(cls, value: str) -> str:
        normalized = value.strip().lower()
        if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
            raise ValueError("Invalid email format.")
        return normalized


class CurrentUserResponse(UserRead):
    pass
