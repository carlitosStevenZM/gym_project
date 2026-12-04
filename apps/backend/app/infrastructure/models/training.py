from __future__ import annotations

import decimal
from datetime import date, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    Text,
    UniqueConstraint,
    desc,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.models.base import Base

if TYPE_CHECKING:
    from app.infrastructure.models.account import AppUser
    from app.infrastructure.models.catalog import Exercise
    from app.infrastructure.models.planning import Routine


class RoutineSession(Base):
    """A historical training session recorded by one user on one day."""

    __tablename__ = "routine_session"
    __table_args__ = (
        Index(
            "ix_routine_session_user_date_desc",
            "user_id",
            desc("session_date"),
        ),
        UniqueConstraint(
            "user_id",
            "session_date",
            name="uq_routine_session_user_date",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
    )
    routine_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("routine.id", ondelete="SET NULL"),
    )
    routine_name: Mapped[str] = mapped_column(Text, nullable=False)
    session_date: Mapped[date] = mapped_column(Date, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    user: Mapped[AppUser] = relationship(back_populates="sessions")
    routine: Mapped[Routine | None] = relationship(back_populates="sessions")

    exercise_records: Mapped[list[ExerciseRecord]] = relationship(
        back_populates="routine_session"
    )


class ExerciseRecord(Base):
    __tablename__ = "exercise_record"
    __table_args__ = (
        Index("ix_exercise_record_routine_session_id", "routine_session_id"),
        Index("ix_exercise_record_exercise_id", "exercise_id"),
        UniqueConstraint(
            "routine_session_id",
            "position",
            name="uq_exercise_record_session_position",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, nullable=False, default=uuid4
    )
    routine_session_id: Mapped[UUID] = mapped_column(
        ForeignKey("routine_session.id", ondelete="CASCADE"), nullable=False
    )
    exercise_id: Mapped[UUID] = mapped_column(
        ForeignKey("exercise.id", ondelete="RESTRICT"), nullable=False
    )
    position: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    routine_session: Mapped[RoutineSession] = relationship(
        back_populates="exercise_records"
    )
    exercise: Mapped[Exercise] = relationship(back_populates="exercise_records")

    exercise_sets: Mapped[list[ExerciseSet]] = relationship(
        back_populates="exercise_record"
    )


class ExerciseSet(Base):
    __tablename__ = "exercise_set"
    __table_args__ = (
        UniqueConstraint(
            "exercise_record_id",
            "set_number",
            name="uq_exercise_set_exercise_record_set",
        ),
        CheckConstraint("reps > 0", name="ck_exercise_set_reps_positive"),
        CheckConstraint("weight_kg >= 0", name="ck_exercise_set_weight_nonnegative"),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, nullable=False, default=uuid4
    )
    exercise_record_id: Mapped[UUID] = mapped_column(
        ForeignKey("exercise_record.id", ondelete="CASCADE"), nullable=False
    )
    set_number: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    reps: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    weight_kg: Mapped[decimal.Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    exercise_record: Mapped[ExerciseRecord] = relationship(
        back_populates="exercise_sets"
    )
