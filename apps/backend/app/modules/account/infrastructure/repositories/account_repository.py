from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.infrastructure.models import AppUser, AuthIdentity, UserSettings


class AccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def find_user_by_email(self, email: str) -> AppUser | None:
        result = await self.session.execute(
            select(AppUser).where(AppUser.email == email)
        )
        return result.scalar_one_or_none()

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
