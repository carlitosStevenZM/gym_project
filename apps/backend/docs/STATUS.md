# Backend status

Last updated: 2026-12-14

## Current phase

Backend project bootstrap.

## Completed

- Neon project `gym_project` created.
- Development database `gym_project_dev` created.
- Database connection string saved locally.
- Backend architecture documented as a modular monolith.
- Backend development rules documented.
- Backend anti-patterns documented.
- D45 and D46 references normalized and merged into `main`.
- Created `pyproject.toml`.
- Added the settled backend dependencies.
- Created `uv.lock`.
- Verified the environment with `uv sync`.
- Verified Python, Ruff, Pyright, Pytest and Uvicorn.
- Created `.env.example` with the `DATABASE_URL` placeholder.
- Created `app/main.py`.
- Added and verified the `/health` endpoint.
- Configured Pyright for the local `.venv`.
- Verified Ruff with `uv run ruff check app`.
- Created `app/core/config.py` for environment-based settings.
- Created `app/infrastructure/database.py` for the asynchronous SQLAlchemy engine and sessions.
- Added SQLAlchemy asyncio support with `sqlalchemy[asyncio]`.
- Verified the connection to Neon with `SELECT 1`.
- Added `scripts/check_database.py` to verify the database connection and report the current database and user.
- Understood conceptually how `config.py` loads settings and how `database.py` creates the async engine and sessions.
- Created the SQLAlchemy declarative base at `app/infrastructure/models/base.py`.
- Initialized the Alembic directory and configuration.
- Configured Alembic to use the async database connection and `Base.metadata`.
- Removed the placeholder database URL from `alembic.ini`; the real URL remains in `.env`.
- Added one representative SQLAlchemy model per module: `AppUser`, `MuscleGroup`, `Routine` and
  `RoutineSession`.
- Registered the models through `app/infrastructure/models/__init__.py`.
- Verified the four tables and their mappers with SQLAlchemy.
- Added the `AuthIdentity` model with its foreign key, relationship, unique constraints and check constraints.
- Registered `AuthIdentity` in `app/infrastructure/models/__init__.py`.
- Verified the account models with Ruff.
- Defined and documented the explicit `ON DELETE` policy for every foreign key.
- Updated the data model, backend development rules and SRS with the foreign-key deletion policy (D51).
- Added the `PasswordResetToken` model with its unique token hash, expiry and user relationship.
- Added the `UserSettings` model as a one-to-one child of `AppUser`.
- Registered `PasswordResetToken` and `UserSettings` in `app/infrastructure/models/__init__.py`.
- Verified all seven registered tables and their mappers.
- Added the `MuscleSubgroup`, `Equipment` and `Exercise` catalog models with their relationships,
  constraints and foreign-key deletion policies.
- Added the `WeeklyTraining` and `WeeklyTrainingDay` planning models with their relationships,
  constraints, day-of-week check and partial active-plan index.
- Registered the catalog and planning models in `app/infrastructure/models/__init__.py`.
- Verified Ruff and SQLAlchemy mapper configuration for all twelve registered tables.
- Added the unique `(routine_id, exercise_id)` constraint to `RoutineExercise` so an exercise can
  appear at most once in a routine.
- Updated D23 and added D52 in the SRS, and synchronized the data model documentation.
- Added the documented query indexes to the SQLAlchemy models and removed the redundant standalone
  `exercise_set` index from the data model.
- Generated the initial Alembic migration `ad71a65b7a73_create_initial_schema.py`.
- Applied the initial migration to the development database.
- Verified the database revision with `uv run alembic current`.
- Verified schema synchronization with `uv run alembic check`; no upgrade operations remain.
- Added the `AuthSession` SQLAlchemy model for persisted refresh-token sessions, including its
  user relationship, unique token hash and `ON DELETE CASCADE` policy.
- Registered `AuthSession` in `Base.metadata` and verified 16 mapped tables with Ruff and Pyright.
- Documented `auth_session` and the JWT access-token plus refresh-token design in both data-model
  documents.
- Generated and reviewed the `auth_session` Alembic migration `d0650fd6697b_add_auth_session.py`.
- Applied the `auth_session` migration to the development database.
- Verified revision `d0650fd6697b` with `uv run alembic current` and schema synchronization with
  `uv run alembic check`; no upgrade operations remain.
- Started the `account` module structure with API, application, domain and infrastructure layers.
- Added the `RegisterRequest` and `UserResponse` Pydantic HTTP schemas.
- Added the `RegisterUserCommand` and `UserResult` application DTOs.
- Added the framework-independent `EmailAlreadyRegisteredError` domain error.
- Added the `AccountRepository` for account lookup and creation of the user, password identity and
  default settings without committing transactions.
- Added the `pydantic[email]` extra for email validation and verified the account scaffolding with
  Ruff and Pyright.
- Recorded backend API URL versioning as D53 in the SRS: public endpoints use `/api/v1` and breaking
  changes use a new major version path.
- Implemented `RegisterUserUseCase` with Argon2id password hashing and one transaction for the user,
  password identity and default settings.
- Added and mounted `POST /api/v1/auth/register` with request/response schemas and domain-error
  mapping.
- Manually verified successful registration, duplicate-email handling with `409`, and invalid-password
  handling with `422`. Ruff and Pyright pass.
- Added the `LoginRequest` Pydantic schema with email normalization and password validation.
- Added the `LoginCommand` and `LoginResult` application DTOs for access token, refresh token and
  authenticated user data.
- Added the repository query for a non-deleted user's password identity with its user eagerly loaded.
- Added JWT settings, access-token generation and opaque refresh-token generation with SHA-256 hashes.
- Implemented `LoginUserUseCase` with password verification, `last_login_at` updates and persisted
  refresh-token sessions.
- Added and mounted `POST /api/v1/auth/login`, returning access token, refresh token and user data;
  invalid credentials map to `401`.
- Manually verified login and inspected the access-token claims. Ruff and Pyright pass.
- Added `RefreshRequest` and `RefreshTokenCommand` for refresh-token rotation.
- Added repository queries for active refresh sessions and session revocation.
- Implemented `RefreshTokenUseCase`, which validates, revokes and replaces refresh-token sessions.
- Added and mounted `POST /api/v1/auth/refresh` with `401` handling for invalid, expired or revoked
  refresh tokens.
- Manually verified refresh success, token rotation, rejection of the previous token and rejection of
  invalid tokens. Ruff and Pyright pass.

## Current task

Complete logout and authenticated-user access for the account module.

## Next tasks

1. Implement `POST /api/v1/auth/logout` and session revocation.
2. Add access-JWT validation and the authenticated-user dependency.
3. Protect the first authenticated endpoint.

## Important rules

- Read `apps/backend/AGENTS.md` before working.
- The real Neon connection string belongs only in `.env`.
- Never commit credentials or secrets.
- All schema changes must use Alembic migrations.
- Do not use `Base.metadata.create_all()`.
- Do not create or modify tables manually.
- Do not modify `main` directly.
- One task or unit of work equals one branch.
- Update this file after completing each task.

## Decisions

- The backend uses a modular monolith.
- Initial modules are `account`, `catalog`, `planning`, `training` and `history`.
- The first implementation uses Python 3.12, `uv`, FastAPI, Pydantic v2, SQLAlchemy async, `asyncpg`, Alembic, Ruff and Pyright.
- Neon hosts the shared development PostgreSQL database.

## Blockers

None.

## Handoff

The account, catalog, planning and training models plus `AuthSession` are registered in
`Base.metadata`, with sixteen tables verified. The initial migration `ad71a65b7a73` and the
`auth_session` migration `d0650fd6697b` are applied to the development database, and Alembic reports
no pending operations. Account registration is implemented and exposed at
`/api/v1/auth/register`; its success, duplicate-email and invalid-password paths were verified
manually. Login is implemented at `/api/v1/auth/login`, including password verification, access JWT
issuance and persisted refresh-token creation. Refresh is implemented at
`/api/v1/auth/refresh`, including rotation and rejection of reused tokens. Continue with logout and
the authenticated-user dependency.
