from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.roles import UserRole
from app.db.session import get_db
from app.models.user import User
from app.schemas.audit import (
    AuditorOverviewResponse,
    ChainVerificationResponse,
    LedgerPageResponse,
    TamperSimulationRequest,
    TamperSimulationResponse,
)
from app.schemas.report import AuditReportPreview
from app.schemas.election import ElectionParticipationSummary
from app.services.audit_service import AuditService
from app.services.report_service import ReportService

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/overview", response_model=AuditorOverviewResponse, summary="Get auditor overview")
def overview(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.AUDITOR, UserRole.ADMIN)),
) -> AuditorOverviewResponse:
    return AuditService.overview(db=db)


@router.get("/participation", response_model=list[ElectionParticipationSummary], summary="Election participation metadata")
def participation(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.AUDITOR, UserRole.ADMIN)),
) -> list[ElectionParticipationSummary]:
    return AuditService.participation_by_election(db=db)


@router.post("/elections/{election_id}/verify-chain", response_model=ChainVerificationResponse, summary="Verify election ledger chain")
def verify_chain(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.AUDITOR, UserRole.ADMIN)),
) -> ChainVerificationResponse:
    return AuditService.verify_chain(db=db, election_id=election_id)


@router.get("/elections/{election_id}/ledger", response_model=LedgerPageResponse, summary="View privacy-safe election ledger")
def ledger(
    election_id: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=200),
    only_invalid: bool = Query(default=False),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.AUDITOR, UserRole.ADMIN)),
) -> LedgerPageResponse:
    return AuditService.get_ledger_entries(
        db=db,
        election_id=election_id,
        page=page,
        page_size=page_size,
        only_invalid=only_invalid,
    )


@router.post("/elections/{election_id}/tamper", response_model=TamperSimulationResponse, summary="Simulate ledger tampering (demo only)")
def tamper(
    election_id: str,
    payload: TamperSimulationRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> TamperSimulationResponse:
    try:
        return AuditService.simulate_tamper(
            db=db,
            election_id=election_id,
            chain_index=payload.chain_index,
            tamper_field=payload.tamper_field,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/elections/{election_id}/report/preview", response_model=AuditReportPreview, summary="Preview election audit report")
def preview_report(
    election_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.AUDITOR, UserRole.ADMIN)),
) -> AuditReportPreview:
    return ReportService.preview_report(db=db, election_id=election_id)


@router.get("/elections/{election_id}/report/export", summary="Export election audit report as JSON or CSV")
def export_report(
    election_id: str,
    format: str = Query(default="json", pattern="^(json|csv)$"),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.AUDITOR, UserRole.ADMIN)),
) -> Response:
    if format == "json":
        content = ReportService.export_json(db=db, election_id=election_id)
        media = "application/json"
    else:
        content = ReportService.export_csv(db=db, election_id=election_id)
        media = "text/csv"

    return Response(
        content=content,
        media_type=media,
        headers={"Content-Disposition": f'attachment; filename="chainvote-audit-{election_id}.{format}"'},
    )
