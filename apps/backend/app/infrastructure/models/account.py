from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.models.base import Base

if TYPE_CHECKING:
    from app.infrastructure.models.planning import Routine
    from app.infrastructure.models.training import RoutineSession


class AppUser(Base):
    """A user account that owns planning and training records."""

    __tablename__ = "app_user"

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    email: Mapped[str] = mapped_column(CITEXT(), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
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
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    routines: Mapped[list[Routine]] = relationship(back_populates="user")
    sessions: Mapped[list[RoutineSession]] = relationship(back_populates="user")

    auth_identities: Mapped[list[AuthIdentity]] = relationship(back_populates="user")


class AuthIdentity(Base):
    __tablename__ = "auth_identity"
    __table_args__ = (
        UniqueConstraint(
            "provider", "provider_subject", name="uq_auth_identity_provider_subject"
        ),
        UniqueConstraint("user_id", "provider", name="uq_auth_identity_user_provider"),
        CheckConstraint(
            "provider IN ('google', 'password')", name="ck_auth_identity_provider"
        ),
        CheckConstraint(
            "("
            "(provider = 'google' AND provider_subject IS NOT NULL "
            "AND password_hash IS NULL) "
            "OR "
            "(provider = 'password' AND provider_subject IS NULL "
            "AND password_hash IS NOT NULL)"
            ")",
            name="ck_auth_identity_provider_credentials",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False
    )
    provider: Mapped[str] = mapped_column(Text, nullable=False)
    provider_subject: Mapped[str | None] = mapped_column(Text)
    password_hash: Mapped[str | None] = mapped_column(Text)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user: Mapped[AppUser] = relationship(back_populates="auth_identities")
