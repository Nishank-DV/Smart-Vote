from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.models.candidate import Candidate
from app.models.election import Election
from app.models.user import User
from app.services.security import create_access_token, hash_password


def make_user(db: Session, role: UserRole, email: str, is_active: bool = True) -> User:
    user = User(
        full_name=email.split("@")[0].title(),
        email=email,
        hashed_password=hash_password("Password@123"),
        role=role,
        is_active=is_active,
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
        title="Phase 4 Analytics Election",
        description="Election used for Phase 4 reporting tests.",
        status=ElectionStatus.ACTIVE,
        start_time=datetime.now(timezone.utc) - timedelta(hours=1),
        end_time=datetime.now(timezone.utc) + timedelta(hours=4),
        created_by=admin.id,
    )
    db.add(election)
    db.flush()

    candidate_a = Candidate(election_id=election.id, name="Candidate A", description="A", symbol=None)
    candidate_b = Candidate(election_id=election.id, name="Candidate B", description="B", symbol=None)
    db.add_all([candidate_a, candidate_b])
    db.commit()
    db.refresh(election)
    db.refresh(candidate_a)
    db.refresh(candidate_b)
    return election, candidate_a, candidate_b


def cast_vote(client: TestClient, voter: User, election_id: str, candidate_id: str) -> dict:
    response = client.post(
        "/api/v1/votes",
        headers={"Authorization": f"Bearer {make_token(voter)}"},
        json={"election_id": election_id, "selected_option_id": candidate_id},
    )
    assert response.status_code == 200
    return response.json()


def test_results_and_analytics_endpoints(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase4-admin@example.com")
    auditor = make_user(db_session, UserRole.AUDITOR, "phase4-auditor@example.com")
    voter_one = make_user(db_session, UserRole.VOTER, "phase4-voter1@example.com")
    voter_two = make_user(db_session, UserRole.VOTER, "phase4-voter2@example.com")

    election, candidate_a, candidate_b = make_active_election_with_candidates(db_session, admin)
    cast_vote(client, voter_one, election.id, candidate_a.id)
    cast_vote(client, voter_two, election.id, candidate_b.id)

    result = client.get(
        f"/api/v1/elections/{election.id}/results",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
    )
    assert result.status_code == 200
    result_payload = result.json()
    assert result_payload["total_votes_cast"] == 2
    assert len(result_payload["candidate_tally"]) == 2
    assert result_payload["leading_vote_count"] == 1
    assert result_payload["is_tie"] is True
    assert result_payload["leading_candidate_id"] is None
    assert result_payload["leading_candidate_name"] is None
    assert result_payload["integrity_summary"]["status"] == "valid"

    analytics = client.get(
        f"/api/v1/elections/{election.id}/analytics",
        headers={"Authorization": f"Bearer {make_token(auditor)}"},
    )
    assert analytics.status_code == 200
    analytics_payload = analytics.json()
    assert analytics_payload["total_eligible_voters"] == 2
    assert analytics_payload["total_votes_cast"] == 2
    assert analytics_payload["non_voted_count"] == 0


def test_close_election_freezes_snapshot(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase4-admin2@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase4-voter3@example.com")
    election, candidate_a, _ = make_active_election_with_candidates(db_session, admin)

    cast_vote(client, voter, election.id, candidate_a.id)

    close_resp = client.post(
        f"/api/v1/elections/{election.id}/close",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
    )
    assert close_resp.status_code == 200
    close_payload = close_resp.json()
    assert close_payload["status"] == "closed"
    assert close_payload["final_total_votes"] == 1
    assert close_payload["final_integrity_status"] == "valid"
    assert close_payload["result_frozen_at"] is not None

    tamper_resp = client.post(
        f"/api/v1/audit/elections/{election.id}/tamper",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
        json={"chain_index": 0, "tamper_field": "current_hash"},
    )
    assert tamper_resp.status_code == 200

    post_close_results = client.get(
        f"/api/v1/elections/{election.id}/results",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
    )
    assert post_close_results.status_code == 200
    frozen_payload = post_close_results.json()
    assert frozen_payload["total_votes_cast"] == 1
    assert frozen_payload["leading_vote_count"] == 1
    assert frozen_payload["is_tie"] is False
    assert frozen_payload["leading_candidate_id"] == candidate_a.id
    assert frozen_payload["leading_candidate_name"] == "Candidate A"
    assert frozen_payload["integrity_summary"]["status"] == "valid"


def test_report_preview_export_and_authz(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase4-admin3@example.com")
    auditor = make_user(db_session, UserRole.AUDITOR, "phase4-auditor2@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase4-voter4@example.com")
    election, candidate_a, _ = make_active_election_with_candidates(db_session, admin)

    cast_vote(client, voter, election.id, candidate_a.id)

    preview_resp = client.get(
        f"/api/v1/audit/elections/{election.id}/report/preview",
        headers={"Authorization": f"Bearer {make_token(auditor)}"},
    )
    assert preview_resp.status_code == 200
    preview_payload = preview_resp.json()
    assert len(preview_payload["report_hash"]) == 64
    assert preview_payload["ledger_entries_count"] == 1

    json_export = client.get(
        f"/api/v1/audit/elections/{election.id}/report/export?format=json",
        headers={"Authorization": f"Bearer {make_token(auditor)}"},
    )
    assert json_export.status_code == 200
    assert "application/json" in (json_export.headers.get("content-type") or "")
    assert 'attachment; filename="chainvote-audit-' in (json_export.headers.get("content-disposition") or "")
    assert '"report_hash"' in json_export.text

    csv_export = client.get(
        f"/api/v1/audit/elections/{election.id}/report/export?format=csv",
        headers={"Authorization": f"Bearer {make_token(auditor)}"},
    )
    assert csv_export.status_code == 200
    assert "text/csv" in (csv_export.headers.get("content-type") or "")
    assert "candidate_tally" in csv_export.text

    forbidden = client.get(
        f"/api/v1/audit/elections/{election.id}/report/preview",
        headers={"Authorization": f"Bearer {make_token(voter)}"},
    )
    assert forbidden.status_code == 403


def test_ledger_invalid_only_filter(client: TestClient, db_session: Session) -> None:
    admin = make_user(db_session, UserRole.ADMIN, "phase4-admin4@example.com")
    auditor = make_user(db_session, UserRole.AUDITOR, "phase4-auditor3@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase4-voter5@example.com")
    election, candidate_a, _ = make_active_election_with_candidates(db_session, admin)

    cast_vote(client, voter, election.id, candidate_a.id)

    tamper = client.post(
        f"/api/v1/audit/elections/{election.id}/tamper",
        headers={"Authorization": f"Bearer {make_token(admin)}"},
        json={"chain_index": 0, "tamper_field": "current_hash"},
    )
    assert tamper.status_code == 200

    verify = client.post(
        f"/api/v1/audit/elections/{election.id}/verify-chain",
        headers={"Authorization": f"Bearer {make_token(auditor)}"},
    )
    assert verify.status_code == 200

    invalid_only = client.get(
        f"/api/v1/audit/elections/{election.id}/ledger?page=1&page_size=25&only_invalid=true",
        headers={"Authorization": f"Bearer {make_token(auditor)}"},
    )
    assert invalid_only.status_code == 200
    entries = invalid_only.json()["entries"]
    assert len(entries) >= 1
    assert all(entry["is_chain_valid"] is False for entry in entries)


def test_receipt_verify_rate_limit(client: TestClient, db_session: Session) -> None:
    from app.api.v1.routes.votes import _receipt_attempts

    _receipt_attempts.clear()

    admin = make_user(db_session, UserRole.ADMIN, "phase4-admin5@example.com")
    voter = make_user(db_session, UserRole.VOTER, "phase4-voter6@example.com")
    election, candidate_a, _ = make_active_election_with_candidates(db_session, admin)

    vote_payload = cast_vote(client, voter, election.id, candidate_a.id)
    receipt_hash = vote_payload["transaction_receipt_hash"]
    headers = {"Authorization": f"Bearer {make_token(voter)}"}

    for _ in range(20):
        response = client.post(
            "/api/v1/votes/receipts/verify",
            headers=headers,
            json={"election_id": election.id, "transaction_receipt_hash": receipt_hash},
        )
        assert response.status_code == 200

    throttled = client.post(
        "/api/v1/votes/receipts/verify",
        headers=headers,
        json={"election_id": election.id, "transaction_receipt_hash": receipt_hash},
    )
    assert throttled.status_code == 429
