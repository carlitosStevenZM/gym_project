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
