"""Phase 4 election result freeze and integrity snapshot fields.

Revision ID: 0004_phase4_results_freeze_fields
Revises: 0003_phase3_cryptographic_ledger
Create Date: 2026-04-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0004_phase4_results_freeze_fields"
down_revision: str | None = "0003_phase3_cryptographic_ledger"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("elections", sa.Column("final_total_votes", sa.Integer(), nullable=True))
    op.add_column("elections", sa.Column("final_turnout_percentage", sa.Float(), nullable=True))
    op.add_column("elections", sa.Column("final_integrity_status", sa.String(length=20), nullable=True))
    op.add_column("elections", sa.Column("final_verified_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("elections", sa.Column("result_frozen_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("elections", "result_frozen_at")
    op.drop_column("elections", "final_verified_at")
    op.drop_column("elections", "final_integrity_status")
    op.drop_column("elections", "final_turnout_percentage")
    op.drop_column("elections", "final_total_votes")
