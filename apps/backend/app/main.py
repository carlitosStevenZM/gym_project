from fastapi import APIRouter, FastAPI

from app.modules.account.api.router import router as account_router

app = FastAPI(title="Gym Project API", version="0.1.0")

api_v1_router = APIRouter(prefix="/api/v1")

api_v1_router.include_router(account_router, prefix="/auth", tags=["account"])

app.include_router(api_v1_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
