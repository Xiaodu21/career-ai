"""健康检查接口。"""

from fastapi import APIRouter

from app.config import get_settings
from app.schemas import HealthResponse

router = APIRouter(tags=["系统"])


@router.get("/health", response_model=HealthResponse, summary="健康检查")
def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        ai_mode="api" if settings.use_api else "mock",
        version="1.0.0",
    )
