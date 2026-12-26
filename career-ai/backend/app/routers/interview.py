"""AI 模拟面试接口。"""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import User
from app.schemas import (
    InterviewAnswerRequest,
    InterviewAnswerResponse,
    InterviewStartRequest,
    InterviewStartResponse,
)
from app.services import answer_interview, start_interview

router = APIRouter(prefix="/interview", tags=["模拟面试"])


@router.post("/start", response_model=InterviewStartResponse, summary="创建模拟面试")
async def interview_start(
    req: InterviewStartRequest,
    response: Response,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> InterviewStartResponse:
    interview_id, questions, used_mock = await start_interview(db, req.model_dump(), user.id)
    response.headers["X-AI-Source"] = "mock" if used_mock else "api"
    return InterviewStartResponse(interview_id=interview_id, questions=questions)


@router.post("/answer", response_model=InterviewAnswerResponse, summary="提交回答并评价")
async def interview_answer(
    req: InterviewAnswerRequest,
    response: Response,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> InterviewAnswerResponse:
    try:
        data, used_mock = await answer_interview(db, req.model_dump(), user.id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    response.headers["X-AI-Source"] = "mock" if used_mock else "api"
    return InterviewAnswerResponse(**data)
