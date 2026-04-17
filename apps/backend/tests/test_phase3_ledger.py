from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.models.candidate import Candidate
from app.models.election import Election
from app.models.user import User
from app.services.ledger_service import LedgerService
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


def make_active_election_with_candidates(db: Session, admin: User) -> tuple[Election, Candidate, Candidate]:
    election = Election(
        title="Phase 3 Integrity Election",
        description="Election used for ledger chain tests.",
        status=ElectionStatus.ACTIVE,
        start_time=datetime.now(timezone.utc) - timedelta(hours=1),
        end_time=datetime.now(timezone.utc) + timedelta(hours=4),
        created_by=admin.id,
    )
    db.add(election)
    db.flush()

    candidate_a = Candidate(
        election_id=election.id,
        name="Candidate A",
        description="A",
        symbol=None,
    )
    candidate_b = Candidate(
        election_id=election.id,
        name="Candidate B",
        description="B",
        symbol=None,
    )
    db.add_all([candidate_a, candidate_b])
    db.commit()
    db.refresh(election)
    db.refresh(candidate_a)
    db.refresh(candidate_b)
    return election, candidate_a, candidate_b


def test_hash_generation_is_deterministic() -> None:
    submitted_at = datetime.now(timezone.utc)
    payload = {
        "election_id": "election-1",
        "anonymized_voter_ref": "ref-123",
        "selected_option_id": "candidate-1",
        "submitted_at": submitted_at,
        "previous_hash": "GENESIS",
        "chain_index": 0,
        "nonce": "abc123",
    }

    first = LedgerService.compute_current_hash(**payload)
    second = LedgerService.compute_current_hash(**payload)

    assert first == second


def test_genesis_and_chain_linkage(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase3admin@example.com")
    voter_one = make_user(db_session, UserRole.VOTER, "phase3voter1@example.com")
    voter_two = make_user(db_session, UserRole.VOTER, "phase3voter2@example.com")
    election, candidate_a, candidate_b = make_active_election_with_candidates(db_session, admin)

    first_resp = client.post(
        "/api/v1/votes",
        headers={"Authorization": f"Bearer {make_token(voter_one)}"},
        json={"election_id": election.id, "selected_option_id": candidate_a.id},
    )
    second_resp = client.post(
        "/api/v1/votes",
        headers={"Authorization": f"Bearer {make_token(voter_two)}"},
        json={"election_id": election.id, "selected_option_id": candidate_b.id},
    )

    assert first_resp.status_code == 200
    assert second_resp.status_code == 200

    report = client.post(
        f"/api/v1/audit/elections/{election.id}/verify-chain",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
    )
    assert report.status_code == 200
    report_payload = report.json()
    assert report_payload["integrity_status"] == "valid"
    assert report_payload["total_nodes_checked"] == 2


def test_receipt_verification_flow(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase3admin2@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase3voter3@example.com")
    election, candidate_a, _ = make_active_election_with_candidates(db_session, admin)

    submit = client.post(
        "/api/v1/votes",
        headers={"Authorization": f"Bearer {make_token(voter)}"},
        json={"election_id": election.id, "selected_option_id": candidate_a.id},
    )
    assert submit.status_code == 200
    receipt_hash = submit.json()["transaction_receipt_hash"]

    verify = client.post(
        "/api/v1/votes/receipts/verify",
        headers={"Authorization": f"Bearer {make_token(voter)}"},
        json={"election_id": election.id, "transaction_receipt_hash": receipt_hash},
    )
    assert verify.status_code == 200
    assert verify.json()["exists_in_ledger"] is True


def test_tamper_detection_on_modified_hash(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase3admin3@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase3voter4@example.com")
    election, candidate_a, _ = make_active_election_with_candidates(db_session, admin)

    cast = client.post(
        "/api/v1/votes",
        headers={"Authorization": f"Bearer {make_token(voter)}"},
        json={"election_id": election.id, "selected_option_id": candidate_a.id},
    )
    assert cast.status_code == 200

    tamper = client.post(
        f"/api/v1/audit/elections/{election.id}/tamper",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
        json={"chain_index": 0, "tamper_field": "current_hash"},
    )
    assert tamper.status_code == 200

    report = client.post(
        f"/api/v1/audit/elections/{election.id}/verify-chain",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
    )
    assert report.status_code == 200
    assert report.json()["integrity_status"] == "invalid"


def test_protected_integrity_endpoint_requires_role(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase3admin4@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase3voter5@example.com")
    election, _, _ = make_active_election_with_candidates(db_session, admin)

    response = client.post(
        f"/api/v1/audit/elections/{election.id}/verify-chain",
        headers={"Authorization": f"Bearer {make_token(voter)}"},
    )
    assert response.status_code == 403
