from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.account.application.dtos import (
    RegisterUserCommand,
    UserResult,
)
from app.modules.account.domain.errors import EmailAlreadyRegisteredError
from app.modules.account.infrastructure.repositories.account_repository import (
    AccountRepository,
)

password_hasher = PasswordHash.recommended()


class RegisterUserUseCase:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = AccountRepository(session)

    async def execute(self, command: RegisterUserCommand) -> UserResult:
        hashed_password = password_hasher.hash(command.password)

        async with self.session.begin():
            existing_user = await self.repository.find_user_by_email(command.email)

            if existing_user is not None:
                raise EmailAlreadyRegisteredError()

            user = self.repository.add_user(
                email=command.email, display_name=command.display_name
            )

            await self.session.flush()

            self.repository.add_password_identity(
                user_id=user.id,
                password_hash=hashed_password,
            )

            self.repository.add_user_settings(user_id=user.id)

        return UserResult(
            id=user.id,
            email=user.email,
            display_name=user.display_name,
        )
