from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class RegisterUserCommand:
    email: str
    display_name: str
    password: str


@dataclass(frozen=True, slots=True)
class UserResult:
    id: UUID
    email: str
    display_name: str


@dataclass(frozen=True, slots=True)
class LoginCommand:
    email: str
    password: str


@dataclass(frozen=True, slots=True)
class LoginResult:
    access_token: str
    refresh_token: str
    user: UserResult


@dataclass(frozen=True, slots=True)
class RefreshTokenCommand:
    refresh_token: str
