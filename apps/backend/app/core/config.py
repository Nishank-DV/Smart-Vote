from functools import lru_cache

from pydantic import ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    APP_NAME: str = "ChainVote API"
    APP_ENV: str = "development"
    APP_VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = "sqlite:///./chainvote.db"

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    JWT_SECRET_KEY: str = "replace-with-a-secure-secret"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_MINUTES: int = 1440

    CHAIN_GENESIS_PREVIOUS_HASH: str = "GENESIS"
    RECEIPT_SECRET_KEY: str = "replace-with-a-receipt-secret"
    DEMO_TAMPER_ENABLED: bool = True
    LOGIN_RATE_LIMIT_PER_MIN: int = 12
    RECEIPT_VERIFY_RATE_LIMIT_PER_MIN: int = 20

    @field_validator("APP_ENV", mode="before")
    @classmethod
    def normalize_app_env(cls, value: str) -> str:
        env = value.strip().lower()
        allowed = {"development", "demo", "staging", "production", "test"}
        if env not in allowed:
            raise ValueError(f"APP_ENV must be one of: {', '.join(sorted(allowed))}.")
        return env

    @field_validator("CORS_ORIGINS")
    @classmethod
    def validate_production_cors_origins(cls, value: str, info: ValidationInfo) -> str:
        app_env = str(info.data.get("APP_ENV", "development"))
        if app_env == "production" and len(cls.parse_cors_origins(value)) == 0:
            raise ValueError("CORS_ORIGINS cannot be empty in production.")
        return value

    @staticmethod
    def parse_cors_origins(value: str) -> list[str]:
        return [origin.strip() for origin in value.split(",") if origin.strip()]

    @property
    def cors_origins_list(self) -> list[str]:
        return self.parse_cors_origins(self.CORS_ORIGINS)

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret(cls, value: str, info: ValidationInfo) -> str:
        app_env = str(info.data.get("APP_ENV", "development"))
        if app_env in {"production", "staging"} and value.startswith("replace-with-"):
            raise ValueError("JWT_SECRET_KEY must be set to a secure value outside development/demo.")
        return value

    @field_validator("RECEIPT_SECRET_KEY")
    @classmethod
    def validate_receipt_secret(cls, value: str, info: ValidationInfo) -> str:
        app_env = str(info.data.get("APP_ENV", "development"))
        if app_env in {"production", "staging"} and value.startswith("replace-with-"):
            raise ValueError("RECEIPT_SECRET_KEY must be set to a secure value outside development/demo.")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
