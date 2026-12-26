"""AI 职业规划接口。"""

from fastapi import APIRouter, Depends, Response

from app.auth import get_current_user
from app.models import User
from app.schemas import CareerPlanRequest, CareerPlanResponse
from app.services import build_career_plan

router = APIRouter(prefix="/career", tags=["职业规划"])


@router.post("/plan", response_model=CareerPlanResponse, summary="生成职业规划")
async def career_plan(
    req: CareerPlanRequest,
    response: Response,
    user: User = Depends(get_current_user),
) -> CareerPlanResponse:
    data, used_mock = await build_career_plan(req.model_dump())
    response.headers["X-AI-Source"] = "mock" if used_mock else "api"
    return CareerPlanResponse(**data)
