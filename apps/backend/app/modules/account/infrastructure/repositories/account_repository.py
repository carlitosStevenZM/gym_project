from datetime import datetime
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.infrastructure.models import AppUser, AuthIdentity, AuthSession, UserSettings


class AccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def find_user_by_email(self, email: str) -> AppUser | None:
        result = await self.session.execute(
            select(AppUser).where(AppUser.email == email)
        )
        return result.scalar_one_or_none()

    def add_auth_session(
        self, user_id: UUID, token_hash: str, expires_at: datetime
    ) -> AuthSession:
        auth_session = AuthSession(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(auth_session)
        return auth_session

    def add_user(self, email: str, display_name: str) -> AppUser:
        user = AppUser(email=email, display_name=display_name)
        self.session.add(user)
        return user

    def add_password_identity(
        self,
        user_id: UUID,
        password_hash: str,
    ) -> AuthIdentity:
        identity = AuthIdentity(
            user_id=user_id,
            provider="password",
            password_hash=password_hash,
        )
        self.session.add(identity)
        return identity

    def add_user_settings(self, user_id: UUID) -> UserSettings:
        settings = UserSettings(
            user_id=user_id,
            default_rest_seconds=90,
            rest_timer_enabled=True,
            weight_unit="kg",
            locale="es-MX",
        )
        self.session.add(settings)
        return settings

    async def find_password_identity_by_email(self, email: str) -> AuthIdentity | None:
        result = await self.session.execute(
            select(AuthIdentity)
            .join(AuthIdentity.user)
            .options(joinedload(AuthIdentity.user))
            .where(
                AppUser.email == email,
                AppUser.deleted_at.is_(None),
                AuthIdentity.provider == "password",
            ),
        )

        return result.scalar_one_or_none()

    async def mark_identity_logged_in(
        self,
        identity_id: UUID,
        logged_in_at: datetime,
    ) -> None:
        await self.session.execute(
            update(AuthIdentity)
            .where(AuthIdentity.id == identity_id)
            .values(last_login_at=logged_in_at)
        )

    async def find_active_auth_session(
        self,
        token_hash: str,
        now: datetime,
    ) -> AuthSession | None:
        result = await self.session.execute(
            select(AuthSession)
            .join(AuthSession.user)
            .options(joinedload(AuthSession.user))
            .where(
                AuthSession.token_hash == token_hash,
                AuthSession.expires_at > now,
                AuthSession.revoked_at.is_(None),
                AppUser.deleted_at.is_(None),
            )
        )

        return result.scalar_one_or_none()

    async def revoke_auth_session(self, session_id: UUID, revoked_at: datetime) -> None:
        await self.session.execute(
            update(AuthSession)
            .where(AuthSession.id == session_id)
            .values(revoked_at=revoked_at, last_used_at=revoked_at)
        )
