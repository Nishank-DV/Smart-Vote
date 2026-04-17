from fastapi import HTTPException, status
from datetime import datetime, timezone
from sqlalchemy.orm import Session, joinedload

from app.core.enums import ElectionStatus
from app.models.candidate import Candidate
from app.models.election import Election
from app.schemas.election import CandidateCreate, CandidateUpdate, ElectionCreate, ElectionUpdate


class ElectionService:
    @staticmethod
    def create_election(db: Session, payload: ElectionCreate, created_by: str) -> Election:
        election = Election(
            title=payload.title.strip(),
            description=payload.description.strip(),
            start_time=payload.start_time,
            end_time=payload.end_time,
            status=ElectionStatus.DRAFT,
            created_by=created_by,
        )
        db.add(election)
        db.commit()
        db.refresh(election)
        return election

    @staticmethod
    def list_elections(db: Session) -> list[Election]:
        return db.query(Election).order_by(Election.created_at.desc()).all()

    @staticmethod
    def get_election(db: Session, election_id: str) -> Election:
        election = (
            db.query(Election)
            .options(joinedload(Election.candidates))
            .filter(Election.id == election_id)
            .first()
        )
        if election is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found.")
        return election

    @staticmethod
    def update_election(db: Session, election_id: str, payload: ElectionUpdate) -> Election:
        election = ElectionService.get_election(db, election_id)
        if election.status == ElectionStatus.CLOSED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Closed elections cannot be modified.")

        if payload.title is not None:
            election.title = payload.title.strip()
        if payload.description is not None:
            election.description = payload.description.strip()
        if payload.start_time is not None:
            election.start_time = payload.start_time
        if payload.end_time is not None:
            election.end_time = payload.end_time

        if election.start_time and election.end_time and election.start_time >= election.end_time:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="start_time must be before end_time.")

        db.commit()
        db.refresh(election)
        return election

    @staticmethod
    def add_candidate(db: Session, election_id: str, payload: CandidateCreate) -> Candidate:
        election = ElectionService.get_election(db, election_id)
        if election.status == ElectionStatus.CLOSED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot add candidates to closed election.")

        candidate = Candidate(
            election_id=election_id,
            name=payload.name.strip(),
            description=payload.description.strip(),
            symbol=payload.symbol,
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
        return candidate

    @staticmethod
    def update_candidate(db: Session, election_id: str, candidate_id: str, payload: CandidateUpdate) -> Candidate:
        election = ElectionService.get_election(db, election_id)
        if election.status == ElectionStatus.CLOSED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot modify candidates for closed election.")

        candidate = (
            db.query(Candidate)
            .filter(Candidate.id == candidate_id)
            .filter(Candidate.election_id == election_id)
            .first()
        )
        if candidate is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found.")

        if payload.name is not None:
            candidate.name = payload.name.strip()
        if payload.description is not None:
            candidate.description = payload.description.strip()
        if payload.symbol is not None:
            candidate.symbol = payload.symbol

        db.commit()
        db.refresh(candidate)
        return candidate

    @staticmethod
    def remove_candidate(db: Session, election_id: str, candidate_id: str) -> None:
        election = ElectionService.get_election(db, election_id)
        if election.status != ElectionStatus.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Candidates can only be removed while election is in draft.",
            )

        candidate = (
            db.query(Candidate)
            .filter(Candidate.id == candidate_id)
            .filter(Candidate.election_id == election_id)
            .first()
        )
        if candidate is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found.")

        db.delete(candidate)
        db.commit()

    @staticmethod
    def activate_election(db: Session, election_id: str) -> Election:
        election = ElectionService.get_election(db, election_id)
        if election.status == ElectionStatus.CLOSED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Closed election cannot be activated.")
        if len(election.candidates) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Election must have at least two candidates before activation.",
            )
        if not election.start_time or not election.end_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Active election requires start_time and end_time.",
            )
        if election.start_time >= election.end_time:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="start_time must be before end_time.")

        election.status = ElectionStatus.ACTIVE
        db.commit()
        db.refresh(election)
        return election

    @staticmethod
    def close_election(db: Session, election_id: str) -> Election:
        election = ElectionService.get_election(db, election_id)
        if election.status == ElectionStatus.CLOSED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Election already closed.")

        from app.services.results_service import ResultsService

        result = ResultsService.get_election_results(db=db, election_id=election_id)
        election.final_total_votes = result.total_votes_cast
        election.final_turnout_percentage = result.turnout_percentage
        election.final_integrity_status = result.integrity_summary.status
        election.final_verified_at = result.integrity_summary.last_verified_at
        election.result_frozen_at = datetime.now(timezone.utc)

        election.status = ElectionStatus.CLOSED
        db.commit()
        db.refresh(election)
        return election
