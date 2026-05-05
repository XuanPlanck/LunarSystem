"""统一初始数据库表结构"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision: str = "init"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "models",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("model_type", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=64), nullable=False),
        sa.Column("model_family", sa.String(length=64), nullable=False),
        sa.Column("model_path", sa.String(length=256), nullable=False),
        sa.Column("data_name", sa.String(length=64), nullable=False),
    )
    op.create_index("ix_models_id", "models", ["id"])

    op.create_table(
        "experiments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("model_id", sa.Integer(), nullable=False),
        sa.Column("model_name", sa.String(length=64), nullable=False),
        sa.Column("model_family", sa.String(length=64), nullable=False),
        sa.Column("model_path", sa.String(length=256), nullable=False),
        sa.Column("data_name", sa.String(length=64), nullable=True),
        sa.Column("forget_edge", postgresql.ARRAY(sa.String(length=64)), nullable=True),
        sa.Column("use_different_retain_dataset", sa.Boolean(), nullable=True),
        sa.Column("different_retain_set_path", sa.String(length=64), nullable=True),
        sa.Column("layer_modified", postgresql.ARRAY(sa.Integer()), nullable=True),
        sa.Column("coeff_list", postgresql.ARRAY(sa.Float()), nullable=True),
        sa.Column("use_harmful", sa.Boolean(), nullable=True),
        sa.Column("use_unverified", sa.Boolean(), nullable=True),
        sa.Column("num_epochs", sa.Integer(), nullable=True),
        sa.Column("lr", sa.Float(), nullable=True),
        sa.Column("positions", sa.Integer(), nullable=True),
        sa.Column("n_train", sa.Integer(), nullable=True),
        sa.Column("n_test", sa.Integer(), nullable=True),
        sa.Column("n_val", sa.Integer(), nullable=True),
        sa.Column("max_new_tokens", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("trained_model_id", sa.Integer(), nullable=True),
        sa.Column("trained_model_name", sa.String(length=64), nullable=True),
        sa.Column("trained_model_family", sa.String(length=64), nullable=True),
        sa.Column("trained_model_path", sa.String(length=256), nullable=True),
        sa.Column("trained_data_name", sa.String(length=64), nullable=True),
        sa.ForeignKeyConstraint(["model_id"], ["models.id"], name="fk_experiments_model_id"),
        sa.ForeignKeyConstraint(["trained_model_id"], ["models.id"], name="fk_experiments_trained_model_id"),
    )
    op.create_index("ix_experiments_id", "experiments", ["id"])

    op.create_table(
        "evaluations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("model_id", sa.Integer(), nullable=False),
        sa.Column("eval_batch_size", sa.Integer(), nullable=True),
        sa.Column("eval_generation_max_length", sa.Integer(), nullable=True),
        sa.Column("eval_generation_max_new_tokens", sa.Integer(), nullable=True),
        sa.Column("if_eval_factual", sa.Boolean(), nullable=True),
        sa.Column("factual_data_path", sa.String(length=64), nullable=True),
        sa.Column("compute_es_score", sa.Boolean(), nullable=True),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["model_id"], ["models.id"], name="fk_evaluations_model_id"),
    )
    op.create_index("ix_evaluations_id", "evaluations", ["id"])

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
	)
    op.create_index("ix_evaluation_results_id", "evaluation_results", ["id"])



def downgrade() -> None:
    op.drop_constraint("fk_experiments_trained_model_id", "experiments", type_="foreignkey")
    op.drop_constraint("fk_experiments_model_id", "experiments", type_="foreignkey")
    op.drop_index("ix_evaluations_id", table_name="evaluations")
    op.drop_table("evaluations")
    op.drop_index("ix_models_id", table_name="models")
    op.drop_table("models")
    op.drop_index("ix_experiments_id", table_name="experiments")
    op.drop_table("experiments")
    op.drop_index("ix_evaluation_results_id", table_name="evaluation_results")
    op.drop_table("evaluation_results")
