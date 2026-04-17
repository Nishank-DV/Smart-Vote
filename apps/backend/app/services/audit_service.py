from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.enums import ElectionStatus
from app.models.election import Election
from app.models.vote import Vote
from app.schemas.audit import (
    AuditorOverviewResponse,
    ChainVerificationResponse,
    LedgerEntrySafe,
    LedgerPageResponse,
    TamperSimulationResponse,
)
from app.schemas.election import ElectionParticipationSummary
from app.services.ledger_service import LedgerService


class AuditService:
    @staticmethod
    def overview(db: Session) -> AuditorOverviewResponse:
        elections = db.query(func.count(Election.id)).scalar() or 0
        active = db.query(func.count(Election.id)).filter(Election.status == ElectionStatus.ACTIVE).scalar() or 0
        total_votes = db.query(func.count(Vote.id)).scalar() or 0

        return AuditorOverviewResponse(
            elections=elections,
            active_elections=active,
            total_votes=total_votes,
        )

    @staticmethod
    def participation_by_election(db: Session) -> list[ElectionParticipationSummary]:
        rows = (
            db.query(
                Election.id,
                Election.title,
                Election.status,
                func.count(Vote.id).label("total_votes"),
                func.count(func.distinct(Vote.voter_id)).label("distinct_voters"),
                func.count(func.distinct(Vote.selected_option_id)).label("options_count"),
            )
            .outerjoin(Vote, Vote.election_id == Election.id)
            .group_by(Election.id)
            .order_by(Election.created_at.desc())
            .all()
        )

        return [
            ElectionParticipationSummary(
                election_id=row.id,
                election_title=row.title,
                status=row.status,
                total_votes=row.total_votes,
                distinct_voters=row.distinct_voters,
                options_count=row.options_count,
            )
            for row in rows
        ]

    @staticmethod
    def get_ledger_entries(db: Session, election_id: str, page: int, page_size: int, only_invalid: bool = False) -> LedgerPageResponse:
        query = db.query(Vote).filter(Vote.election_id == election_id)
        if only_invalid:
            query = query.filter(Vote.is_chain_valid.is_(False))
        query = query.order_by(Vote.chain_index.asc())
        total = query.count()
        records = query.offset((page - 1) * page_size).limit(page_size).all()

        return LedgerPageResponse(
            election_id=election_id,
            total_entries=total,
            page=page,
            page_size=page_size,
            entries=[
                LedgerEntrySafe(
                    chain_index=item.chain_index,
                    submitted_at=item.submitted_at,
                    previous_hash=item.previous_hash,
                    current_hash=item.current_hash,
                    transaction_hash=item.transaction_hash,
                    anonymized_voter_ref=item.anonymized_voter_ref,
                    is_chain_valid=item.is_chain_valid,
                )
                for item in records
            ],
        )

    @staticmethod
    def verify_chain(db: Session, election_id: str) -> ChainVerificationResponse:
        votes = db.query(Vote).filter(Vote.election_id == election_id).order_by(Vote.chain_index.asc()).all()
        report = LedgerService.verify_chain(election_id=election_id, votes=votes)

        broken = set(report.corrupted_indices)
        for item in votes:
            item.is_chain_valid = item.chain_index not in broken
        db.commit()

        return report

    @staticmethod
    def simulate_tamper(db: Session, election_id: str, chain_index: int, tamper_field: str) -> TamperSimulationResponse:
        if settings.APP_ENV not in {"development", "demo"} or not settings.DEMO_TAMPER_ENABLED:
            raise ValueError("Tamper simulation is disabled outside demo/development mode.")

        vote = (
            db.query(Vote)
            .filter(Vote.election_id == election_id)
            .filter(Vote.chain_index == chain_index)
            .first()
        )
        if vote is None:
            raise ValueError("Ledger node not found for tamper simulation.")

        if tamper_field == "current_hash":
            vote.current_hash = f"TAMPERED-{vote.current_hash[9:]}"
        elif tamper_field == "previous_hash":
            vote.previous_hash = f"BROKEN-{vote.previous_hash[7:]}"
        else:
            raise ValueError("Unsupported tamper_field. Use current_hash or previous_hash.")

        db.commit()

        return TamperSimulationResponse(
            election_id=election_id,
            chain_index=chain_index,
            tampered_field=tamper_field,
            message="Ledger tamper simulation applied. Run chain verification to observe detection.",
        )
