"""FastAPI 应用入口。"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routers import career, health, interview, resume, skills

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="职航 AI · 大学生智能职业发展与面试指导平台",
    description=(
        "学生端 MVP：AI 职业规划、能力画像、智能简历、文字模拟面试。"
        "默认 Mock 模式无需密钥即可演示；配置 OpenAI 兼容服务后可切换真实模型。"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(career.router, prefix="/api")
app.include_router(skills.router, prefix="/api")
app.include_router(resume.router, prefix="/api")
app.include_router(interview.router, prefix="/api")
