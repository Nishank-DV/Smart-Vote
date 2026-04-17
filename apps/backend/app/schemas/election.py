from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import ElectionStatus


class ElectionCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=10, max_length=4000)
    start_time: datetime | None = None
    end_time: datetime | None = None


class ElectionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=160)
    description: str | None = Field(default=None, min_length=10, max_length=4000)
    start_time: datetime | None = None
    end_time: datetime | None = None


class CandidateCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=5, max_length=2000)
    symbol: str | None = Field(default=None, max_length=255)


class CandidateUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, min_length=5, max_length=2000)
    symbol: str | None = Field(default=None, max_length=255)


class CandidateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    election_id: str
    name: str
    description: str
    symbol: str | None
    created_at: datetime
    updated_at: datetime


class ElectionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: str
    status: ElectionStatus
    start_time: datetime | None
    end_time: datetime | None
    created_by: str
    final_total_votes: int | None = None
    final_turnout_percentage: float | None = None
    final_integrity_status: str | None = None
    final_verified_at: datetime | None = None
    result_frozen_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class ElectionDetail(ElectionRead):
    candidates: list[CandidateRead] = Field(default_factory=list)


class ElectionParticipationSummary(BaseModel):
    election_id: str
    election_title: str
    status: ElectionStatus
    total_votes: int
    distinct_voters: int
    options_count: int
