from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IDMixin


class Vote(Base, IDMixin):
    __tablename__ = "votes"
    __table_args__ = (
        UniqueConstraint("election_id", "voter_id", name="uq_votes_election_voter"),
        UniqueConstraint("election_id", "chain_index", name="uq_votes_election_chain_index"),
        UniqueConstraint("transaction_hash", name="uq_votes_transaction_hash"),
    )

    election_id: Mapped[str] = mapped_column(String(36), ForeignKey("elections.id"), nullable=False)
    voter_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    selected_option_id: Mapped[str] = mapped_column(String(36), ForeignKey("candidates.id"), nullable=False)
    chain_index: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    previous_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    current_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    transaction_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    nonce: Mapped[str] = mapped_column(String(64), nullable=False)
    anonymized_voter_ref: Mapped[str] = mapped_column(String(128), nullable=False)
    is_chain_valid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    election = relationship("Election", back_populates="votes")
    voter = relationship("User", back_populates="votes")
    candidate = relationship("Candidate", back_populates="votes")
