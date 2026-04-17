from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.roles import UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.election import (
    CandidateCreate,
    CandidateRead,
    CandidateUpdate,
    ElectionCreate,
    ElectionDetail,
    ElectionRead,
    ElectionUpdate,
)
from app.schemas.report import ElectionAnalyticsResponse, ElectionResultResponse
from app.services.election_service import ElectionService
from app.services.results_service import ResultsService

router = APIRouter(prefix="/elections", tags=["elections"])


@router.post("", response_model=ElectionRead, summary="Create election (admin only)")
def create_election(
    payload: ElectionCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(UserRole.ADMIN)),
) -> ElectionRead:
    election = ElectionService.create_election(db=db, payload=payload, created_by=admin.id)
    return ElectionRead.model_validate(election)


@router.get("", response_model=list[ElectionRead], summary="List elections")
def list_elections(db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.ADMIN, UserRole.AUDITOR, UserRole.VOTER))) -> list[ElectionRead]:
    elections = ElectionService.list_elections(db=db)
    return [ElectionRead.model_validate(item) for item in elections]


@router.get("/{election_id}/results", response_model=ElectionResultResponse, summary="Get live election tally")
def election_results(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.AUDITOR, UserRole.VOTER)),
) -> ElectionResultResponse:
    return ResultsService.get_election_results(db=db, election_id=election_id)


@router.get("/{election_id}/analytics", response_model=ElectionAnalyticsResponse, summary="Get election turnout analytics")
def election_analytics(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.AUDITOR)),
) -> ElectionAnalyticsResponse:
    return ResultsService.get_election_analytics(db=db, election_id=election_id)


@router.get("/{election_id}", response_model=ElectionDetail, summary="Get election detail")
def get_election(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.AUDITOR, UserRole.VOTER)),
) -> ElectionDetail:
    election = ElectionService.get_election(db=db, election_id=election_id)
    return ElectionDetail.model_validate(election)


@router.patch("/{election_id}", response_model=ElectionRead, summary="Update election (admin only)")
def update_election(
    election_id: str,
    payload: ElectionUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> ElectionRead:
    election = ElectionService.update_election(db=db, election_id=election_id, payload=payload)
    return ElectionRead.model_validate(election)


@router.post("/{election_id}/activate", response_model=ElectionRead, summary="Activate election (admin only)")
def activate_election(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> ElectionRead:
    election = ElectionService.activate_election(db=db, election_id=election_id)
    return ElectionRead.model_validate(election)


@router.post("/{election_id}/close", response_model=ElectionRead, summary="Close election (admin only)")
def close_election(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> ElectionRead:
    election = ElectionService.close_election(db=db, election_id=election_id)
    return ElectionRead.model_validate(election)


@router.get("/{election_id}/candidates", response_model=list[CandidateRead], summary="List election candidates")
def list_candidates(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.AUDITOR, UserRole.VOTER)),
) -> list[CandidateRead]:
    election = ElectionService.get_election(db=db, election_id=election_id)
    return [CandidateRead.model_validate(candidate) for candidate in election.candidates]


@router.post("/{election_id}/candidates", response_model=CandidateRead, summary="Add candidate (admin only)")
def add_candidate(
    election_id: str,
    payload: CandidateCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> CandidateRead:
    candidate = ElectionService.add_candidate(db=db, election_id=election_id, payload=payload)
    return CandidateRead.model_validate(candidate)


@router.patch("/{election_id}/candidates/{candidate_id}", response_model=CandidateRead, summary="Update candidate (admin only)")
def update_candidate(
    election_id: str,
    candidate_id: str,
    payload: CandidateUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> CandidateRead:
    candidate = ElectionService.update_candidate(db=db, election_id=election_id, candidate_id=candidate_id, payload=payload)
    return CandidateRead.model_validate(candidate)


@router.delete(
    "/{election_id}/candidates/{candidate_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Remove candidate (admin only)",
)
def remove_candidate(
    election_id: str,
    candidate_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> Response:
    ElectionService.remove_candidate(db=db, election_id=election_id, candidate_id=candidate_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
