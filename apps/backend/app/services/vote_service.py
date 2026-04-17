import secrets
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.core.config import settings
from app.models.candidate import Candidate
from app.models.election import Election
from app.models.user import User
from app.models.vote import Vote
from app.schemas.vote import ReceiptVerifyResponse, VoteSubmitRequest
from app.services.ledger_service import LedgerService


class VoteService:
    @staticmethod
    def submit_vote(db: Session, voter: User, payload: VoteSubmitRequest) -> Vote:
        if not voter.is_active or voter.role != UserRole.VOTER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only active voters can submit votes.",
            )

        try:
            # Election row lock ensures chain tip reads and writes remain consistent under concurrent voting.
            election = (
                db.query(Election)
                .filter(Election.id == payload.election_id)
                .with_for_update()
                .first()
            )
            if election is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found.")
            if election.status != ElectionStatus.ACTIVE:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Voting is only allowed for active elections.")

            candidate = (
                db.query(Candidate)
                .filter(Candidate.id == payload.selected_option_id)
                .filter(Candidate.election_id == payload.election_id)
                .first()
            )
            if candidate is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected option does not exist.")

            existing = (
                db.query(Vote)
                .filter(Vote.election_id == payload.election_id)
                .filter(Vote.voter_id == voter.id)
                .first()
            )
            if existing is not None:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Vote already recorded for this election.")

            last_vote = (
                db.query(Vote)
                .filter(Vote.election_id == payload.election_id)
                .order_by(Vote.chain_index.desc())
                .with_for_update()
                .first()
            )

            chain_index = (last_vote.chain_index + 1) if last_vote else 0
            previous_hash = last_vote.current_hash if last_vote else settings.CHAIN_GENESIS_PREVIOUS_HASH
            submitted_at = datetime.now(timezone.utc)
            nonce = secrets.token_hex(16)
            anonymized_voter_ref = LedgerService.anonymize_voter_reference(payload.election_id, voter.id)
            current_hash = LedgerService.compute_current_hash(
                election_id=payload.election_id,
                anonymized_voter_ref=anonymized_voter_ref,
                selected_option_id=payload.selected_option_id,
                submitted_at=submitted_at,
                previous_hash=previous_hash,
                chain_index=chain_index,
                nonce=nonce,
            )
            transaction_hash = LedgerService.compute_transaction_hash(
                election_id=payload.election_id,
                current_hash=current_hash,
                nonce=nonce,
                chain_index=chain_index,
            )

            vote = Vote(
                election_id=payload.election_id,
                voter_id=voter.id,
                selected_option_id=payload.selected_option_id,
                chain_index=chain_index,
                submitted_at=submitted_at,
                previous_hash=previous_hash,
                current_hash=current_hash,
                transaction_hash=transaction_hash,
                nonce=nonce,
                anonymized_voter_ref=anonymized_voter_ref,
                is_chain_valid=True,
            )
            db.add(vote)
            db.commit()
            db.refresh(vote)
            return vote
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Vote could not be recorded due to concurrent update. Please retry.",
            ) from exc

    @staticmethod
    def has_voted(db: Session, election_id: str, voter_id: str) -> bool:
        return (
            db.query(Vote)
            .filter(Vote.election_id == election_id)
            .filter(Vote.voter_id == voter_id)
            .first()
            is not None
        )

    @staticmethod
    def verify_receipt(db: Session, election_id: str, transaction_receipt_hash: str) -> ReceiptVerifyResponse:
        vote = (
            db.query(Vote)
            .filter(Vote.election_id == election_id)
            .filter(Vote.transaction_hash == transaction_receipt_hash)
            .first()
        )
        if vote is None:
            return ReceiptVerifyResponse(
                election_id=election_id,
                transaction_receipt_hash=transaction_receipt_hash,
                exists_in_ledger=False,
                message="Receipt not found in the election ledger.",
            )

        return ReceiptVerifyResponse(
            election_id=election_id,
            transaction_receipt_hash=transaction_receipt_hash,
            exists_in_ledger=True,
            chain_index=vote.chain_index,
            submitted_at=vote.submitted_at,
            message="Receipt is present in the election ledger.",
        )
