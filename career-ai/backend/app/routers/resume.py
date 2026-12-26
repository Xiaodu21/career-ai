"""AI 简历生成与保存接口。"""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import User
from app.schemas import (
    ResumeGenerateRequest,
    ResumeGenerateResponse,
    ResumeRecord,
    ResumeSaveRequest,
    ResumeSaveResponse,
)
from app.services import generate_resume, get_resume, save_resume

router = APIRouter(prefix="/resume", tags=["智能简历"])


@router.post("/generate", response_model=ResumeGenerateResponse, summary="生成简历")
async def resume_generate(
    req: ResumeGenerateRequest,
    response: Response,
    user: User = Depends(get_current_user),
) -> ResumeGenerateResponse:
    data, used_mock = await generate_resume(req.model_dump())
    response.headers["X-AI-Source"] = "mock" if used_mock else "api"
    return ResumeGenerateResponse(**data)


@router.post("/save", response_model=ResumeSaveResponse, summary="保存简历")
def resume_save(
    req: ResumeSaveRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ResumeSaveResponse:
    resume = save_resume(db, req.model_dump(), user.id)
    return ResumeSaveResponse(id=resume.id, message="saved")


@router.get("/{resume_id}", response_model=ResumeRecord, summary="读取简历")
def resume_read(
    resume_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ResumeRecord:
    resume = get_resume(db, resume_id, user.id)
    if resume is None:
        raise HTTPException(status_code=404, detail="简历不存在")
    return ResumeRecord(
        id=resume.id,
        title=resume.title,
        content=resume.content,
        sections=resume.sections or {},
        created_at=resume.created_at.isoformat() if resume.created_at else "",
        updated_at=resume.updated_at.isoformat() if resume.updated_at else "",
    )
