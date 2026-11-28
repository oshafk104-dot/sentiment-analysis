"""SQLAlchemy models for accounts, predictions, and prediction batches."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    and_,
    func,
)
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship

from api.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False, unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    analyses: Mapped[list["Analysis"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    batches: Mapped[list["Batch"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Batch(Base):
    __tablename__ = "batches"
    __table_args__ = (
        UniqueConstraint("id", "user_id", name="uq_batches_id_user_id"),
        CheckConstraint("total_reviews > 0", name="ck_batches_total_reviews_positive"),
        CheckConstraint("positive_count >= 0", name="ck_batches_positive_count_nonnegative"),
        CheckConstraint("negative_count >= 0", name="ck_batches_negative_count_nonnegative"),
        CheckConstraint("neutral_count >= 0", name="ck_batches_neutral_count_nonnegative"),
        Index("ix_batches_user_created_at", "user_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    total_reviews: Mapped[int] = mapped_column(Integer, nullable=False)
    positive_count: Mapped[int] = mapped_column(Integer, nullable=False)
    negative_count: Mapped[int] = mapped_column(Integer, nullable=False)
    neutral_count: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="batches")
    analyses: Mapped[list["Analysis"]] = relationship(
        back_populates="batch",
        primaryjoin=lambda: and_(
            Batch.id == foreign(Analysis.batch_id), Batch.user_id == Analysis.user_id
        ),
    )


class Analysis(Base):
    __tablename__ = "analyses"
    __table_args__ = (
        ForeignKeyConstraint(
            ["batch_id", "user_id"],
            ["batches.id", "batches.user_id"],
            name="fk_analyses_batch_owner",
            ondelete="CASCADE",
        ),
        CheckConstraint("sentiment IN ('positive', 'negative', 'neutral')", name="ck_analyses_sentiment"),
        CheckConstraint("confidence >= 0 AND confidence <= 1", name="ck_analyses_confidence_range"),
        CheckConstraint("positive_score >= 0 AND positive_score <= 1", name="ck_analyses_positive_score_range"),
        CheckConstraint("negative_score >= 0 AND negative_score <= 1", name="ck_analyses_negative_score_range"),
        Index("ix_analyses_user_created_at", "user_id", "created_at"),
        Index("ix_analyses_user_batch", "user_id", "batch_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    batch_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    review_text: Mapped[str] = mapped_column(Text, nullable=False)
    sentiment: Mapped[str] = mapped_column(String(16), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    positive_score: Mapped[float] = mapped_column(Float, nullable=False)
    negative_score: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped[User] = relationship(back_populates="analyses")
    batch: Mapped[Batch | None] = relationship(
        back_populates="analyses",
        primaryjoin=lambda: and_(
            Batch.id == foreign(Analysis.batch_id), Batch.user_id == Analysis.user_id
        ),
    )
