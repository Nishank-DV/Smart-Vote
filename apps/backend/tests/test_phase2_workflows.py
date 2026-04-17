from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.models.candidate import Candidate
from app.models.election import Election
from app.models.user import User
from app.api.v1.routes.auth import _login_attempts
from app.services.security import create_access_token, hash_password


def make_user(db: Session, role: UserRole, email: str, password: str = "Password@123") -> User:
    user = User(
        full_name=email.split("@")[0].title(),
        email=email,
        hashed_password=hash_password(password),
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


def test_login_success(client: TestClient, db_session: Session) -> None:
    make_user(db_session, UserRole.ADMIN, "admin@example.com")

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "Password@123"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert "access_token" in payload
    assert payload["token_type"] == "bearer"


def test_protected_route_requires_auth(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_role_based_authorization_blocks_voter_from_admin_action(client: TestClient, db_session: Session) -> None:
    voter = make_user(db_session, UserRole.VOTER, "voter@example.com")
    token = make_token(voter)

    response = client.post(
        "/api/v1/elections",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Election A",
            "description": "Election for role guard testing.",
            "start_time": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            "end_time": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
        },
    )

    assert response.status_code == 403


def test_admin_can_create_election(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "admin2@example.com")
    token = make_token(admin)

    response = client.post(
        "/api/v1/elections",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "General Election",
            "description": "Election creation from admin route.",
            "start_time": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            "end_time": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "draft"


def test_duplicate_vote_prevention(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "admin3@example.com")
    voter = make_user(db_session, UserRole.VOTER, "voter2@example.com")

    election = Election(
        title="Vote Once Election",
        description="Duplicate vote prevention test.",
        status=ElectionStatus.ACTIVE,
        start_time=datetime.now(timezone.utc) - timedelta(hours=1),
        end_time=datetime.now(timezone.utc) + timedelta(hours=2),
        created_by=admin.id,
    )
    db_session.add(election)
    db_session.flush()

    candidate = Candidate(
        election_id=election.id,
        name="Candidate 1",
        description="Candidate for duplicate vote test",
        symbol=None,
    )
    db_session.add(candidate)
    db_session.commit()

    voter_token = make_token(voter)
    payload = {"election_id": election.id, "selected_option_id": candidate.id}

    first = client.post("/api/v1/votes", headers={"Authorization": f"Bearer {voter_token}"}, json=payload)
    second = client.post("/api/v1/votes", headers={"Authorization": f"Bearer {voter_token}"}, json=payload)

    assert first.status_code == 200
    assert second.status_code == 409


def test_login_rate_limit_after_repeated_failures(client: TestClient, db_session: Session) -> None:
    _login_attempts.clear()
    make_user(db_session, UserRole.ADMIN, "admin-rate-limit@example.com", password="CorrectPassword@123")

    for _ in range(12):
        failed = client.post(
            "/api/v1/auth/login",
            json={"email": "admin-rate-limit@example.com", "password": "WrongPassword@123"},
        )
        assert failed.status_code == 401

    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": "admin-rate-limit@example.com", "password": "WrongPassword@123"},
    )
    assert blocked.status_code == 429
