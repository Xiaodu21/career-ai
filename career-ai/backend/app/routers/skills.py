"""能力画像接口。"""

from fastapi import APIRouter, Response

from app.schemas import SkillsAnalyzeRequest, SkillsAnalyzeResponse
from app.services import analyze_skills

router = APIRouter(prefix="/skills", tags=["能力画像"])


@router.post("/analyze", response_model=SkillsAnalyzeResponse, summary="分析能力画像")
async def skills_analyze(
    req: SkillsAnalyzeRequest, response: Response
) -> SkillsAnalyzeResponse:
    data, used_mock = await analyze_skills(req.model_dump())
    response.headers["X-AI-Source"] = "mock" if used_mock else "api"
    return SkillsAnalyzeResponse(**data)
