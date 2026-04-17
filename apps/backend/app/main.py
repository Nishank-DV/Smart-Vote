import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.session import engine
from app.middleware import RequestContextMiddleware

setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info(
        "starting backend",
        extra={
            "app_env": settings.APP_ENV,
            "app_version": settings.APP_VERSION,
            "api_prefix": settings.API_V1_STR,
            "cors_origins": ",".join(settings.cors_origins_list),
        },
    )

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("database connection ok", extra={"database_url": settings.DATABASE_URL.split("@")[-1]})
    except Exception:
        logger.exception("database connection failed")
        raise

    yield
    logger.info("stopping backend")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {
        "name": settings.APP_NAME,
        "message": "ChainVote backend foundation is running.",
        "docs": f"{settings.API_V1_STR}/docs",
    }
