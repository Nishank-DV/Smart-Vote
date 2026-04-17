from datetime import datetime

from pydantic import BaseModel


class AuditorOverviewResponse(BaseModel):
    elections: int
    active_elections: int
    total_votes: int
    integrity_panel_status: str = "phase_3_active"


class LedgerEntrySafe(BaseModel):
    chain_index: int
    submitted_at: datetime
    previous_hash: str
    current_hash: str
    transaction_hash: str
    anonymized_voter_ref: str
    is_chain_valid: bool


class LedgerPageResponse(BaseModel):
    election_id: str
    total_entries: int
    page: int
    page_size: int
    entries: list[LedgerEntrySafe]


class ChainVerificationResponse(BaseModel):
    election_id: str
    total_nodes_checked: int
    integrity_status: str
    first_corrupted_index: int | None
    corrupted_indices: list[int]
    message: str
    last_verified_at: datetime


class TamperSimulationRequest(BaseModel):
    chain_index: int
    tamper_field: str = "current_hash"


class TamperSimulationResponse(BaseModel):
    election_id: str
    chain_index: int
    tampered_field: str
    message: str
