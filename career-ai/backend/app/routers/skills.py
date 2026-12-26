"""能力画像接口。"""

from fastapi import APIRouter, Depends, Response

from app.auth import get_current_user
from app.models import User
from app.schemas import SkillsAnalyzeRequest, SkillsAnalyzeResponse
from app.services import analyze_skills

router = APIRouter(prefix="/skills", tags=["能力画像"])


@router.post("/analyze", response_model=SkillsAnalyzeResponse, summary="分析能力画像")
async def skills_analyze(
    req: SkillsAnalyzeRequest,
    response: Response,
    user: User = Depends(get_current_user),
) -> SkillsAnalyzeResponse:
    data, used_mock = await analyze_skills(req.model_dump())
    response.headers["X-AI-Source"] = "mock" if used_mock else "api"
    return SkillsAnalyzeResponse(**data)
