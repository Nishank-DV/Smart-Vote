import subprocess
import sys

from app.core.config import settings


def main() -> None:
    if settings.DATABASE_URL.startswith("sqlite"):
        from app.db.base import Base
        from app.db.session import engine
        from app.models import candidate, election, user, vote  # noqa: F401

        Base.metadata.create_all(bind=engine)
        print("SQLite schema ensured via SQLAlchemy metadata.")
        return

    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)
    print("PostgreSQL migrations applied via Alembic.")


if __name__ == "__main__":
    main()
