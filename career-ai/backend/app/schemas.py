"""Pydantic 请求与响应模型，字段与 API_CONTRACT.md 一一对应。"""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CareerPlanRequest(BaseModel):
    major: str = Field(..., min_length=1, max_length=100)
    grade: str = Field(..., min_length=1, max_length=50)
    interests: str = Field("", max_length=500)
    skills: list[str] = Field(default_factory=list)
    target: str = Field("", max_length=100)


class CareerPlanResponse(BaseModel):
    direction: str
    roles: list[str]
    skill_priorities: list[str]
    roadmap: list[str]
    advice: str


class SkillItem(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    score: int = Field(..., ge=0, le=100)


class SkillsAnalyzeRequest(BaseModel):
    target: str = Field("", max_length=100)
    skills: list[SkillItem] = Field(default_factory=list)


class SkillsAnalyzeResponse(BaseModel):
    summary: str
    strengths: list[str]
    gaps: list[str]
    suggestions: list[str]


class ResumeGenerateRequest(BaseModel):
    name: str = Field("", max_length=50)
    phone: str = Field("", max_length=50)
    email: str = Field("", max_length=100)
    education: str = Field("", max_length=200)
    target: str = Field("", max_length=100)
    skills: list[str] = Field(default_factory=list)
    projects: str = Field("", max_length=2000)


class ResumeGenerateResponse(BaseModel):
    title: str
    content: str
    sections: dict[str, Any]
    notice: str


class ResumeSaveRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    sections: dict[str, Any] = Field(default_factory=dict)


class ResumeSaveResponse(BaseModel):
    id: int
    message: str


class ResumeRecord(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    sections: dict[str, Any]
    created_at: str = ""
    updated_at: str = ""


class InterviewStartRequest(BaseModel):
    target: str = Field(..., min_length=1, max_length=100)
    level: str = Field("初级", max_length=50)
    count: int = Field(5, ge=1, le=20)


class InterviewStartResponse(BaseModel):
    interview_id: int
    questions: list[str]


class InterviewAnswerRequest(BaseModel):
    interview_id: int
    question: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)


class InterviewAnswerResponse(BaseModel):
    score: int
    strengths: list[str]
    improvements: list[str]
    sample_answer: str
    overall: str


class PhoneRegisterRequest(BaseModel):
    phone: str = Field(..., pattern=r"^1\d{10}$")
    password: str = Field(..., min_length=6, max_length=128)


class PhoneLoginRequest(BaseModel):
    phone: str = Field(..., pattern=r"^1\d{10}$")
    password: str = Field(..., min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: int
    phone: str
    name: str


class LoginResponse(BaseModel):
    token: str
    user: UserResponse


class HealthResponse(BaseModel):
    status: str
    ai_mode: str
    version: str
