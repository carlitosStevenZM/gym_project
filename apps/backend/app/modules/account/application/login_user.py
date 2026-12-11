from datetime import UTC, datetime, timedelta

from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.account.application.dtos import (
    LoginCommand,
    LoginResult,
    UserResult,
)
from app.modules.account.domain.errors import InvalidCredentialsError
from app.modules.account.infrastructure.repositories.account_repository import (
    AccountRepository,
)
from app.modules.account.infrastructure.security.tokens import (
    create_access_token,
    create_refresh_token,
)

password_hasher = PasswordHash.recommended()


class LoginUserUseCase:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = AccountRepository(session)

    async def execute(self, command: LoginCommand) -> LoginResult:
        async with self.session.begin():
            identity = await self.repository.find_password_identity_by_email(
                command.email
            )

            if identity is None or identity.password_hash is None:
                raise InvalidCredentialsError()

            if not password_hasher.verify(command.password, identity.password_hash):
                raise InvalidCredentialsError()

            user = identity.user
            now = datetime.now(UTC)
            access_token = create_access_token(user.id)
            refresh_token, refresh_token_hash = create_refresh_token()
            refresh_expires_at = now + timedelta(
                days=settings.refresh_token_expire_days
            )

            await self.repository.mark_identity_logged_in(
                identity_id=identity.id, logged_in_at=now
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
