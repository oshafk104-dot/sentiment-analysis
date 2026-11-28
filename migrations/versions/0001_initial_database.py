"""Create account and prediction history tables."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial_database"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )

    op.create_table(
        "batches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("total_reviews", sa.Integer(), nullable=False),
        sa.Column("positive_count", sa.Integer(), nullable=False),
        sa.Column("negative_count", sa.Integer(), nullable=False),
        sa.Column("neutral_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("id", "user_id", name="uq_batches_id_user_id"),
        sa.CheckConstraint("total_reviews > 0", name="ck_batches_total_reviews_positive"),
        sa.CheckConstraint("positive_count >= 0", name="ck_batches_positive_count_nonnegative"),
        sa.CheckConstraint("negative_count >= 0", name="ck_batches_negative_count_nonnegative"),
        sa.CheckConstraint("neutral_count >= 0", name="ck_batches_neutral_count_nonnegative"),
    )
    op.create_index("ix_batches_user_created_at", "batches", ["user_id", "created_at"])

    op.create_table(
        "analyses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("batch_id", sa.Integer(), nullable=True),
        sa.Column("review_text", sa.Text(), nullable=False),
        sa.Column("sentiment", sa.String(length=16), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("positive_score", sa.Float(), nullable=False),
        sa.Column("negative_score", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["batch_id", "user_id"], ["batches.id", "batches.user_id"], name="fk_analyses_batch_owner", ondelete="CASCADE"),
        sa.CheckConstraint("sentiment IN ('positive', 'negative', 'neutral')", name="ck_analyses_sentiment"),
        sa.CheckConstraint("confidence >= 0 AND confidence <= 1", name="ck_analyses_confidence_range"),
        sa.CheckConstraint("positive_score >= 0 AND positive_score <= 1", name="ck_analyses_positive_score_range"),
        sa.CheckConstraint("negative_score >= 0 AND negative_score <= 1", name="ck_analyses_negative_score_range"),
    )
    op.create_index("ix_analyses_user_created_at", "analyses", ["user_id", "created_at"])
    op.create_index("ix_analyses_user_batch", "analyses", ["user_id", "batch_id"])


def downgrade() -> None:
    op.drop_index("ix_analyses_user_batch", table_name="analyses")
    op.drop_index("ix_analyses_user_created_at", table_name="analyses")
    op.drop_table("analyses")
    op.drop_index("ix_batches_user_created_at", table_name="batches")
    op.drop_table("batches")
    op.drop_table("users")
