from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    ForeignKey,
    Index,
    SmallInteger,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.models.base import Base

if TYPE_CHECKING:
    from app.infrastructure.models.planning import RoutineExercise
    from app.infrastructure.models.training import ExerciseRecord


class MuscleGroup(Base):
    """A global catalog group used to order exercise navigation."""

    __tablename__ = "muscle_group"

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False
    )
    slug: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[int] = mapped_column(
        SmallInteger,
        unique=True,
        nullable=False,
    )

    muscle_subgroups: Mapped[list[MuscleSubgroup]] = relationship(
        back_populates="muscle_group"
    )
    exercises: Mapped[list[Exercise]] = relationship(back_populates="muscle_group")


class MuscleSubgroup(Base):
    __tablename__ = "muscle_subgroup"

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False
    )
    muscle_group_id: Mapped[UUID] = mapped_column(
        ForeignKey("muscle_group.id", ondelete="RESTRICT"), nullable=False
    )
    slug: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)

    muscle_group: Mapped[MuscleGroup] = relationship(back_populates="muscle_subgroups")
    exercises: Mapped[list[Exercise]] = relationship(back_populates="muscle_subgroup")


class Equipment(Base):
    __tablename__ = "equipment"

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False
    )
    slug: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)

    exercises: Mapped[list[Exercise]] = relationship(back_populates="equipment")


class Exercise(Base):
    __tablename__ = "exercise"
    __table_args__ = (
        Index(
            "ix_exercise_active_muscle_group",
            "muscle_group_id",
            postgresql_where=text("is_active"),
        ),
        UniqueConstraint(
            "external_source", "external_id", name="uq_exercise_external_source_id"
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False
    )
    muscle_group_id: Mapped[UUID] = mapped_column(
        ForeignKey("muscle_group.id", ondelete="RESTRICT"), nullable=False
    )
    primary_muscle_subgroup_id: Mapped[UUID] = mapped_column(
        ForeignKey("muscle_subgroup.id", ondelete="RESTRICT"), nullable=False
    )
    equipment_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("equipment.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    name_source: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)
    external_source: Mapped[str] = mapped_column(Text, nullable=False)
    external_id: Mapped[str] = mapped_column(Text, nullable=False)

    muscle_group: Mapped[MuscleGroup] = relationship(back_populates="exercises")
    muscle_subgroup: Mapped[MuscleSubgroup] = relationship(back_populates="exercises")
    equipment: Mapped[Equipment] = relationship(back_populates="exercises")

    routine_exercises: Mapped[list[RoutineExercise]] = relationship(
        back_populates="exercise"
    )

    exercise_records: Mapped[list[ExerciseRecord]] = relationship(
        back_populates="exercise"
    )
