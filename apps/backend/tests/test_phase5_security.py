from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.models.candidate import Candidate
from app.models.election import Election
from app.models.user import User
from app.services.security import create_access_token, hash_password


def make_user(db: Session, role: UserRole, email: str) -> User:
    user = User(
        full_name=email.split("@")[0].title(),
        email=email,
        hashed_password=hash_password("Password@123"),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def make_token(user: User) -> str:
    token, _ = create_access_token(subject=user.id, role=user.role.value)
    return token


def test_tamper_simulation_blocked_outside_demo_environment(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase5-admin@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase5-voter@example.com")

    election = Election(
        title="Phase 5 Tamper Guard Election",
        description="Safety guard test for tamper endpoint.",
        status=ElectionStatus.ACTIVE,
        start_time=datetime.now(timezone.utc) - timedelta(hours=1),
        end_time=datetime.now(timezone.utc) + timedelta(hours=2),
        created_by=admin.id,
    )
    db_session.add(election)
    db_session.flush()

    candidate = Candidate(
        election_id=election.id,
        name="Candidate Secure",
        description="Security test candidate",
        symbol=None,
    )
    db_session.add(candidate)
    db_session.commit()

    vote_resp = client.post(
        "/api/v1/votes",
        headers={"Authorization": f"Bearer {make_token(voter)}"},
        json={"election_id": election.id, "selected_option_id": candidate.id},
    )
    assert vote_resp.status_code == 200

    original_env = settings.APP_ENV
    original_demo_flag = settings.DEMO_TAMPER_ENABLED

    try:
        settings.APP_ENV = "production"
        settings.DEMO_TAMPER_ENABLED = True

        tamper_resp = client.post(
            f"/api/v1/audit/elections/{election.id}/tamper",
            headers={"Authorization": f"Bearer {make_token(admin)}"},
            json={"chain_index": 0, "tamper_field": "current_hash"},
        )
        assert tamper_resp.status_code == 400
        assert "disabled" in tamper_resp.json()["detail"].lower()
    finally:
        settings.APP_ENV = original_env
        settings.DEMO_TAMPER_ENABLED = original_demo_flag
