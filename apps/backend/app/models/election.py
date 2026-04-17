from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import ElectionStatus
from app.db.base import Base, IDMixin, TimestampMixin


class Election(Base, IDMixin, TimestampMixin):
    __tablename__ = "elections"

    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ElectionStatus] = mapped_column(
        Enum(ElectionStatus, name="election_status"),
        default=ElectionStatus.DRAFT,
        nullable=False,
    )
    start_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    end_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    final_total_votes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    final_turnout_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    final_integrity_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    final_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    result_frozen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    creator = relationship("User", back_populates="created_elections")
    candidates = relationship("Candidate", back_populates="election", cascade="all, delete-orphan")
    votes = relationship("Vote", back_populates="election")
