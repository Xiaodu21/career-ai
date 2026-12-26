"""业务服务层：编排 AI 调用与数据库持久化。"""

from typing import Any

from sqlalchemy.orm import Session

from app.ai_service import get_ai_service
from app.models import Interview, InterviewAnswer, Resume


async def build_career_plan(payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    return await get_ai_service().complete("career_plan", payload)


async def analyze_skills(payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    return await get_ai_service().complete("skills_analyze", payload)


async def generate_resume(payload: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    return await get_ai_service().complete("resume_generate", payload)


def save_resume(db: Session, payload: dict[str, Any], user_id: int) -> Resume:
    resume = Resume(
        user_id=user_id,
        title=payload["title"],
        content=payload["content"],
        sections=payload.get("sections") or {},
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


def get_resume(db: Session, resume_id: int, user_id: int) -> Resume | None:
    return (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == user_id)
        .first()
    )


async def start_interview(
    db: Session, payload: dict[str, Any], user_id: int
) -> tuple[int, list[str], bool]:
    data, used_mock = await get_ai_service().complete("interview_questions", payload)
    interview = Interview(
        user_id=user_id,
        target=payload["target"],
        level=payload["level"],
        questions=data["questions"],
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview.id, data["questions"], used_mock


async def answer_interview(
    db: Session, payload: dict[str, Any], user_id: int
) -> tuple[dict[str, Any], bool]:
    interview_id = payload["interview_id"]
    interview = (
        db.query(Interview)
        .filter(Interview.id == interview_id, Interview.user_id == user_id)
        .first()
    )
    if interview is None:
        raise LookupError(f"面试记录 {interview_id} 不存在")

    data, used_mock = await get_ai_service().complete("interview_feedback", payload)
    answer = InterviewAnswer(
        interview_id=interview_id,
        question=payload["question"],
        answer=payload["answer"],
        score=data["score"],
        strengths=data["strengths"],
        improvements=data["improvements"],
        sample_answer=data["sample_answer"],
        overall=data["overall"],
    )
    db.add(answer)
    db.commit()
    db.refresh(answer)
    return data, used_mock
