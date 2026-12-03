from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.models.base import Base

if TYPE_CHECKING:
    from app.infrastructure.models.account import AppUser
    from app.infrastructure.models.catalog import Exercise
    from app.infrastructure.models.training import RoutineSession


class Routine(Base):
    """A reusable group of exercises for one training day."""

    __tablename__ = "routine"

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user: Mapped[AppUser] = relationship(back_populates="routines")

    sessions: Mapped[list[RoutineSession]] = relationship(back_populates="routine")
    weekly_training_days: Mapped[list[WeeklyTrainingDay]] = relationship(
        back_populates="routine"
    )
    routine_exercises: Mapped[list[RoutineExercise]] = relationship(
        back_populates="routine"
    )


class WeeklyTraining(Base):
    __tablename__ = "weekly_training"
    __table_args__ = (
        Index(
            "ix_weekly_training_one_active_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("is_active"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, nullable=False, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    user: Mapped[AppUser] = relationship(back_populates="weekly_trainings")

    weekly_training_days: Mapped[list[WeeklyTrainingDay]] = relationship(
        back_populates="weekly_training"
    )


class WeeklyTrainingDay(Base):
    __tablename__ = "weekly_training_day"
    __table_args__ = (
        Index("ix_weekly_training_day_weekly_training_id", "weekly_training_id"),
        UniqueConstraint(
            "weekly_training_id",
            "day_of_week",
            name="uq_weekly_training_day_training_day",
        ),
        CheckConstraint(
            "day_of_week BETWEEN 1 AND 7", name="ck_weekly_training_day_day_of_week"
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, nullable=False, default=uuid4
    )
    weekly_training_id: Mapped[UUID] = mapped_column(
        ForeignKey("weekly_training.id", ondelete="CASCADE"), nullable=False
    )
    day_of_week: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    routine_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("routine.id", ondelete="SET NULL"), nullable=True
    )

    routine: Mapped[Routine | None] = relationship(
        back_populates="weekly_training_days"
    )
    weekly_training: Mapped[WeeklyTraining] = relationship(
        back_populates="weekly_training_days"
    )


class RoutineExercise(Base):
    __tablename__ = "routine_exercise"
    __table_args__ = (
        UniqueConstraint(
            "routine_id",
            "position",
            name="uq_routine_exercise_routine_position",
            deferrable=True,
            initially="DEFERRED",
        ),
        UniqueConstraint(
            "routine_id",
            "exercise_id",
            name="uk_routine_exercise_routine_id_exercise_id",
        ),
        CheckConstraint(
            "target_reps_min <= target_reps_max", name="ck_routine_exercise_target_reps"
        ),
        CheckConstraint(
            "target_sets BETWEEN 1 AND 20", name="ck_routine_exercise_target_sets"
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, nullable=False, default=uuid4
    )
    routine_id: Mapped[UUID] = mapped_column(
        ForeignKey("routine.id", ondelete="CASCADE"), nullable=False
    )
    exercise_id: Mapped[UUID] = mapped_column(
        ForeignKey("exercise.id", ondelete="RESTRICT"), nullable=False
    )
    position: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    target_sets: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    target_reps_min: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    target_reps_max: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    routine: Mapped[Routine] = relationship(back_populates="routine_exercises")
    exercise: Mapped[Exercise] = relationship(back_populates="routine_exercises")
