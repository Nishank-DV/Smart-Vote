"""Phase 3 cryptographic ledger fields and constraints.

Revision ID: 0003_phase3_cryptographic_ledger
Revises: 0002_phase2_auth_elections_votes
Create Date: 2026-04-14
"""

from collections.abc import Sequence
import hashlib
import json

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003_phase3_cryptographic_ledger"
down_revision: str | None = "0002_phase2_auth_elections_votes"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _sha256(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def _stable_payload(
    election_id: str,
    voter_ref: str,
    selected_option_id: str,
    submitted_at: str,
    previous_hash: str,
    chain_index: int,
    nonce: str,
) -> str:
    payload = {
        "chain_index": chain_index,
        "election_id": election_id,
        "nonce": nonce,
        "previous_hash": previous_hash,
        "selected_option_id": selected_option_id,
        "submitted_at": submitted_at,
        "voter_ref": voter_ref,
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def upgrade() -> None:
    op.add_column("votes", sa.Column("chain_index", sa.Integer(), nullable=True))
    op.add_column("votes", sa.Column("transaction_hash", sa.String(length=128), nullable=True))
    op.add_column("votes", sa.Column("nonce", sa.String(length=64), nullable=True))
    op.add_column("votes", sa.Column("anonymized_voter_ref", sa.String(length=128), nullable=True))
    op.add_column("votes", sa.Column("is_chain_valid", sa.Boolean(), server_default=sa.true(), nullable=False))

    bind = op.get_bind()
    rows = bind.execute(
        sa.text(
            """
            SELECT id, election_id, voter_id, selected_option_id, submitted_at
            FROM votes
            ORDER BY election_id, submitted_at, id
            """
        )
    ).fetchall()

    last_hash_by_election: dict[str, str] = {}
    next_index_by_election: dict[str, int] = {}

    for row in rows:
        election_id = row.election_id
        chain_index = next_index_by_election.get(election_id, 0)
        previous_hash = last_hash_by_election.get(election_id, "GENESIS")
        nonce = _sha256(f"{row.id}:{row.voter_id}")[:32]
        voter_ref = _sha256(f"{row.election_id}:{row.voter_id}:phase3-migration")
        submitted_at = row.submitted_at.isoformat() if row.submitted_at is not None else ""
        current_hash = _sha256(
            _stable_payload(
                election_id=election_id,
                voter_ref=voter_ref,
                selected_option_id=row.selected_option_id,
                submitted_at=submitted_at,
                previous_hash=previous_hash,
                chain_index=chain_index,
                nonce=nonce,
            )
        )
        transaction_hash = _sha256(f"{election_id}:{chain_index}:{current_hash}:{nonce}:phase3-migration")

        bind.execute(
            sa.text(
                """
                UPDATE votes
                SET chain_index = :chain_index,
                    previous_hash = :previous_hash,
                    current_hash = :current_hash,
                    transaction_hash = :transaction_hash,
                    nonce = :nonce,
                    anonymized_voter_ref = :voter_ref,
                    is_chain_valid = true
                WHERE id = :vote_id
                """
            ),
            {
                "chain_index": chain_index,
                "previous_hash": previous_hash,
                "current_hash": current_hash,
                "transaction_hash": transaction_hash,
                "nonce": nonce,
                "voter_ref": voter_ref,
                "vote_id": row.id,
            },
        )

        last_hash_by_election[election_id] = current_hash
        next_index_by_election[election_id] = chain_index + 1

    op.alter_column("votes", "chain_index", nullable=False)
    op.alter_column("votes", "previous_hash", nullable=False)
    op.alter_column("votes", "current_hash", nullable=False)
    op.alter_column("votes", "transaction_hash", nullable=False)
    op.alter_column("votes", "nonce", nullable=False)
    op.alter_column("votes", "anonymized_voter_ref", nullable=False)

    op.create_unique_constraint("uq_votes_election_chain_index", "votes", ["election_id", "chain_index"])
    op.create_unique_constraint("uq_votes_transaction_hash", "votes", ["transaction_hash"])
    op.create_index(op.f("ix_votes_chain_index"), "votes", ["chain_index"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_votes_chain_index"), table_name="votes")
    op.drop_constraint("uq_votes_transaction_hash", "votes", type_="unique")
    op.drop_constraint("uq_votes_election_chain_index", "votes", type_="unique")
    op.drop_column("votes", "is_chain_valid")
    op.drop_column("votes", "anonymized_voter_ref")
    op.drop_column("votes", "nonce")
    op.drop_column("votes", "transaction_hash")
    op.drop_column("votes", "chain_index")
