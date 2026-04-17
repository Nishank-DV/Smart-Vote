from datetime import datetime

from pydantic import BaseModel, Field

from app.core.enums import ElectionStatus


class CandidateTallyItem(BaseModel):
    candidate_id: str
    candidate_name: str
    votes: int
    percentage: float


class IntegritySummary(BaseModel):
    status: str
    total_nodes_checked: int
    first_corrupted_index: int | None = None
    corrupted_indices: list[int] = Field(default_factory=list)
    last_verified_at: datetime


class ElectionResultResponse(BaseModel):
    election_id: str
    election_title: str
    election_status: ElectionStatus
    total_votes_cast: int
    turnout_count: int
    turnout_percentage: float
    candidate_tally: list[CandidateTallyItem]
    leading_candidate_id: str | None = None
    leading_candidate_name: str | None = None
    leading_vote_count: int = 0
    is_tie: bool = False
    integrity_summary: IntegritySummary
    last_updated: datetime


class VoteTrendPoint(BaseModel):
    bucket: str
    votes: int


class ElectionAnalyticsResponse(BaseModel):
    election_id: str
    election_title: str
    total_registered_voters: int
    total_eligible_voters: int
    total_votes_cast: int
    non_voted_count: int
    turnout_percentage: float
    election_progress_status: str
    participation_trend: list[VoteTrendPoint]
    generated_at: datetime


class AuditReportPreview(BaseModel):
    report_hash: str
    generated_at: datetime
    election_id: str
    election_title: str
    election_status: ElectionStatus
    total_votes_cast: int
    turnout_percentage: float
    integrity_summary: IntegritySummary
    candidate_tally: list[CandidateTallyItem]
    ledger_entries_count: int
    notes: str
