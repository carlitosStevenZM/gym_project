from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_session
from app.modules.account.api.schemas import (
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RegisterRequest,
    UserResponse,
)
from app.modules.account.application.dtos import (
    LoginCommand,
    RefreshTokenCommand,
    RegisterUserCommand,
)
from app.modules.account.application.login_user import LoginUserUseCase
from app.modules.account.application.refresh_token import RefreshTokenUseCase
from app.modules.account.application.register_user import RegisterUserUseCase
from app.modules.account.domain.errors import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)

router = APIRouter()


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register_user(
    request: RegisterRequest, session: Annotated[AsyncSession, Depends(get_session)]
) -> UserResponse | JSONResponse:
    command = RegisterUserCommand(
        email=str(request.email),
        display_name=request.display_name,
        password=request.password,
    )

    use_case = RegisterUserUseCase(session)

    try:
        result = await use_case.execute(command)
    except EmailAlreadyRegisteredError:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "error": {
                    "code": "email_already_registered",
                    "message": "El correo ya fue registrado.",
                }
            },
        )

    return UserResponse(
        id=result.id,
        email=result.email,
        display_name=result.display_name,
    )


@router.post("/login", response_model=LoginResponse)
async def login_user(
    request: LoginRequest, session: Annotated[AsyncSession, Depends(get_session)]
) -> LoginResponse | JSONResponse:
    command = LoginCommand(email=str(request.email), password=request.password)

    use_case = LoginUserUseCase(session)

    try:
        result = await use_case.execute(command)
    except InvalidCredentialsError:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "error": {
                    "code": "invalid_credentials",
                    "message": "Las credenciales no son válidas",
                }
            },
        )

    return LoginResponse(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        user=UserResponse(
            id=result.user.id,
            email=result.user.email,
            display_name=result.user.display_name,
        ),
    )


@router.post("/refresh", response_model=LoginResponse)
async def refresh_session(
    request: RefreshRequest, session: Annotated[AsyncSession, Depends(get_session)]
) -> LoginResponse | JSONResponse:
    command = RefreshTokenCommand(refresh_token=request.refresh_token)
    use_case = RefreshTokenUseCase(session)

    try:
        result = await use_case.execute(command)
    except InvalidRefreshTokenError:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "error": {
                    "code": "invalid_refresh_token",
                    "message": "El refresh token no es válido",
                },
            },
        )
    return LoginResponse(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        user=UserResponse(
            id=result.user.id,
            email=result.user.email,
            display_name=result.user.display_name,
        ),
    )
