from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.config import settings
from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.db.session import get_db
from app.models.election import Election
from app.models.user import User
from app.schemas.vote import ReceiptVerifyRequest, ReceiptVerifyResponse, VoteSubmitRequest, VoteSubmitResponse, VoterElectionCard
from app.services.vote_service import VoteService

router = APIRouter(prefix="/votes", tags=["votes"])

_receipt_rate_window = timedelta(minutes=1)
_receipt_rate_limit = settings.RECEIPT_VERIFY_RATE_LIMIT_PER_MIN
_receipt_attempts: dict[str, list[datetime]] = {}


@router.post("", response_model=VoteSubmitResponse, summary="Submit vote (voter only)")
def submit_vote(
    payload: VoteSubmitRequest,
    db: Session = Depends(get_db),
    voter: User = Depends(require_roles(UserRole.VOTER)),
) -> VoteSubmitResponse:
    vote = VoteService.submit_vote(db=db, voter=voter, payload=payload)
    return VoteSubmitResponse(
        vote_id=vote.id,
        election_id=vote.election_id,
        selected_option_id=vote.selected_option_id,
        chain_index=vote.chain_index,
        submitted_at=vote.submitted_at,
        transaction_receipt_hash=vote.transaction_hash,
        ledger_status="hash_chained",
    )


@router.get("/my-elections", response_model=list[VoterElectionCard], summary="List active elections with vote status")
def my_elections(
    db: Session = Depends(get_db),
    voter: User = Depends(require_roles(UserRole.VOTER)),
) -> list[VoterElectionCard]:
    elections = db.query(Election).filter(Election.status == ElectionStatus.ACTIVE).order_by(Election.start_time.asc()).all()
    return [
        VoterElectionCard(
            election_id=election.id,
            title=election.title,
            description=election.description,
            start_time=election.start_time,
            end_time=election.end_time,
            has_voted=VoteService.has_voted(db=db, election_id=election.id, voter_id=voter.id),
        )
        for election in elections
    ]


@router.post("/receipts/verify", response_model=ReceiptVerifyResponse, summary="Verify vote receipt presence")
def verify_receipt(
    payload: ReceiptVerifyRequest,
    request: Request,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.VOTER, UserRole.ADMIN, UserRole.AUDITOR)),
) -> ReceiptVerifyResponse:
    client_id = request.client.host if request.client else "unknown"
    now = datetime.now(timezone.utc)
    attempts = _receipt_attempts.get(client_id, [])
    attempts = [stamp for stamp in attempts if now - stamp <= _receipt_rate_window]
    if len(attempts) >= _receipt_rate_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many receipt verification attempts. Please retry shortly.",
        )
    attempts.append(now)
    _receipt_attempts[client_id] = attempts

    return VoteService.verify_receipt(
        db=db,
        election_id=payload.election_id,
        transaction_receipt_hash=payload.transaction_receipt_hash,
    )
