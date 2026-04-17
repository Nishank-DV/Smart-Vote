from collections import defaultdict
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.models.candidate import Candidate
from app.models.election import Election
from app.models.user import User
from app.models.vote import Vote
from app.schemas.report import (
    CandidateTallyItem,
    ElectionAnalyticsResponse,
    ElectionResultResponse,
    IntegritySummary,
    VoteTrendPoint,
)
from app.services.ledger_service import LedgerService


class ResultsService:
    @staticmethod
    def _get_election(db: Session, election_id: str) -> Election:
        election = db.get(Election, election_id)
        if election is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found.")
        return election

    @staticmethod
    def _candidate_tally(db: Session, election_id: str) -> tuple[list[CandidateTallyItem], int]:
        candidates = db.query(Candidate).filter(Candidate.election_id == election_id).all()
        rows = (
            db.query(Vote.selected_option_id, func.count(Vote.id).label("vote_count"))
            .filter(Vote.election_id == election_id)
            .group_by(Vote.selected_option_id)
            .all()
        )
        vote_map = {row.selected_option_id: int(row.vote_count) for row in rows}
        total_votes = sum(vote_map.values())

        tally: list[CandidateTallyItem] = []
        for candidate in candidates:
            count = vote_map.get(candidate.id, 0)
            percentage = (count / total_votes * 100) if total_votes > 0 else 0.0
            tally.append(
                CandidateTallyItem(
                    candidate_id=candidate.id,
                    candidate_name=candidate.name,
                    votes=count,
                    percentage=round(percentage, 2),
                )
            )
        tally.sort(key=lambda item: item.votes, reverse=True)
        return tally, total_votes

    @staticmethod
    def _integrity_summary(db: Session, election_id: str) -> IntegritySummary:
        votes = db.query(Vote).filter(Vote.election_id == election_id).order_by(Vote.chain_index.asc()).all()
        report = LedgerService.verify_chain(election_id=election_id, votes=votes)
        return IntegritySummary(
            status=report.integrity_status,
            total_nodes_checked=report.total_nodes_checked,
            first_corrupted_index=report.first_corrupted_index,
            corrupted_indices=report.corrupted_indices,
            last_verified_at=report.last_verified_at,
        )

    @staticmethod
    def get_election_results(db: Session, election_id: str) -> ElectionResultResponse:
        election = ResultsService._get_election(db, election_id)
        tally, total_votes = ResultsService._candidate_tally(db, election_id)

        eligible_voters = (
            db.query(func.count(User.id))
            .filter(User.role == UserRole.VOTER)
            .filter(User.is_active.is_(True))
            .scalar()
            or 0
        )
        turnout_pct = (total_votes / eligible_voters * 100) if eligible_voters > 0 else 0.0

        integrity = ResultsService._integrity_summary(db, election_id)

        leading_candidate_id: str | None = None
        leading_candidate_name: str | None = None
        leading_vote_count = 0
        is_tie = False
        if tally:
            leading_vote_count = tally[0].votes
            if leading_vote_count > 0:
                leaders = [item for item in tally if item.votes == leading_vote_count]
                is_tie = len(leaders) > 1
                if not is_tie:
                    leading_candidate_id = leaders[0].candidate_id
                    leading_candidate_name = leaders[0].candidate_name

        if election.status == ElectionStatus.CLOSED:
            if election.final_total_votes is not None:
                total_votes = election.final_total_votes
            if election.final_turnout_percentage is not None:
                turnout_pct = election.final_turnout_percentage
            if election.final_integrity_status and election.final_verified_at:
                integrity = IntegritySummary(
                    status=election.final_integrity_status,
                    total_nodes_checked=total_votes,
                    first_corrupted_index=None,
                    corrupted_indices=[],
                    last_verified_at=election.final_verified_at,
                )

        return ElectionResultResponse(
            election_id=election.id,
            election_title=election.title,
            election_status=election.status,
            total_votes_cast=total_votes,
            turnout_count=total_votes,
            turnout_percentage=round(turnout_pct, 2),
            candidate_tally=tally,
            leading_candidate_id=leading_candidate_id,
            leading_candidate_name=leading_candidate_name,
            leading_vote_count=leading_vote_count,
            is_tie=is_tie,
            integrity_summary=integrity,
            last_updated=datetime.now(timezone.utc),
        )

    @staticmethod
    def get_election_analytics(db: Session, election_id: str) -> ElectionAnalyticsResponse:
        election = ResultsService._get_election(db, election_id)
        _, total_votes = ResultsService._candidate_tally(db, election_id)

        total_registered_voters = db.query(func.count(User.id)).filter(User.role == UserRole.VOTER).scalar() or 0
        total_eligible_voters = (
            db.query(func.count(User.id))
            .filter(User.role == UserRole.VOTER)
            .filter(User.is_active.is_(True))
            .scalar()
            or 0
        )
        non_voted = max(total_eligible_voters - total_votes, 0)
        turnout_pct = (total_votes / total_eligible_voters * 100) if total_eligible_voters > 0 else 0.0

        votes = db.query(Vote).filter(Vote.election_id == election_id).order_by(Vote.submitted_at.asc()).all()
        buckets: dict[str, int] = defaultdict(int)
        for vote in votes:
            ts = vote.submitted_at
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            bucket = ts.astimezone(timezone.utc).strftime("%Y-%m-%d %H:00")
            buckets[bucket] += 1

        trend = [VoteTrendPoint(bucket=key, votes=value) for key, value in sorted(buckets.items())]

        if election.status == ElectionStatus.CLOSED:
            progress = "finalized"
        elif election.status == ElectionStatus.ACTIVE:
            progress = "in_progress"
        else:
            progress = "not_started"

        return ElectionAnalyticsResponse(
            election_id=election.id,
            election_title=election.title,
            total_registered_voters=total_registered_voters,
            total_eligible_voters=total_eligible_voters,
            total_votes_cast=total_votes,
            non_voted_count=non_voted,
            turnout_percentage=round(turnout_pct, 2),
            election_progress_status=progress,
            participation_trend=trend,
            generated_at=datetime.now(timezone.utc),
        )
