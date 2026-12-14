from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.account.application.dtos import (
    LoginResult,
    RefreshTokenCommand,
    UserResult,
)
from app.modules.account.domain.errors import InvalidRefreshTokenError
from app.modules.account.infrastructure.repositories.account_repository import (
    AccountRepository,
)
from app.modules.account.infrastructure.security.tokens import (
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
)


class RefreshTokenUseCase:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = AccountRepository(session)

    async def execute(self, command: RefreshTokenCommand) -> LoginResult:
        now = datetime.now(UTC)
        token_hash = hash_refresh_token(command.refresh_token)

        async with self.session.begin():
            auth_session = await self.repository.find_active_auth_session(
                token_hash=token_hash, now=now
            )
            if auth_session is None:
                raise InvalidRefreshTokenError()

            user = auth_session.user
            access_token = create_access_token(user.id)
            refresh_token, refresh_token_hash = create_refresh_token()
            refresh_expires_at = now + timedelta(
                days=settings.refresh_token_expire_days
            )

            await self.repository.revoke_auth_session(
                session_id=auth_session.id, revoked_at=now
            )

            self.repository.add_auth_session(
                user_id=user.id,
                token_hash=refresh_token_hash,
                expires_at=refresh_expires_at,
            )

        return LoginResult(
            access_token=access_token,
            refresh_token=refresh_token,
            user=UserResult(
                id=user.id, email=user.email, display_name=user.display_name
            ),
        )
