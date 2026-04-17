from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VoteSubmitRequest(BaseModel):
    election_id: str
    selected_option_id: str


class VoteSubmitResponse(BaseModel):
    vote_id: str
    election_id: str
    selected_option_id: str
    chain_index: int
    submitted_at: datetime
    transaction_receipt_hash: str
    ledger_status: str


class ReceiptVerifyRequest(BaseModel):
    election_id: str
    transaction_receipt_hash: str


class ReceiptVerifyResponse(BaseModel):
    election_id: str
    transaction_receipt_hash: str
    exists_in_ledger: bool
    chain_index: int | None = None
    submitted_at: datetime | None = None
    message: str


class VoterElectionCard(BaseModel):
    election_id: str
    title: str
    description: str
    start_time: datetime | None
    end_time: datetime | None
    has_voted: bool


class VoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    election_id: str
    voter_id: str
    selected_option_id: str
    submitted_at: datetime
