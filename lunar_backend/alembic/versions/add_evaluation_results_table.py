"""add evaluation results table

Revision ID: add_evaluation_results_table
Revises: init
Create Date: 2026-04-24
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "add_evaluation_results_table"
down_revision: str | None = "init"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
	op.create_table(
		"evaluation_results",
		sa.Column("id", sa.Integer(), primary_key=True),
		sa.Column("eval_id", sa.Integer(), nullable=False),
		sa.Column("eval_type", sa.String(length=32), nullable=False),
		sa.Column("gt_loss_per_token", sa.Float(), nullable=True),
		sa.Column("gt_loss", sa.Float(), nullable=True),
		sa.Column("probs", sa.Float(), nullable=True),
		sa.Column("num_token_gt", sa.Float(), nullable=True),
		sa.Column("mrr", sa.Float(), nullable=True),
		sa.Column("hit_rate", sa.Float(), nullable=True),
		sa.Column("perplexity", sa.Float(), nullable=True),
		sa.Column("rouge1_recall", sa.Float(), nullable=True),
		sa.Column("rougeL_recall", sa.Float(), nullable=True),
		sa.Column("es_score", sa.Float(), nullable=True),
		sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
		sa.ForeignKeyConstraint(["eval_id"], ["evaluations.id"], name="fk_evaluation_results_eval_id"),
		sa.UniqueConstraint("eval_id", "eval_type", name="uq_evaluation_results_eval_type"),
	)
	op.create_index("ix_evaluation_results_id", "evaluation_results", ["id"])


def downgrade() -> None:
	op.drop_index("ix_evaluation_results_id", table_name="evaluation_results")
	op.drop_table("evaluation_results")
