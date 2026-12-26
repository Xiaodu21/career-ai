"""FastAPI 应用入口。"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import init_db
from app.routers import admin, auth, career, health, interview, resume, skills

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
app.include_router(auth.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(career.router, prefix="/api")
app.include_router(skills.router, prefix="/api")
app.include_router(resume.router, prefix="/api")
app.include_router(interview.router, prefix="/api")

# 独立 API 版本路径，避免公网网关复用旧版本的接口缓存。
for api_router in (health.router, auth.router, admin.router, career.router, skills.router, resume.router, interview.router):
    app.include_router(api_router, prefix="/api/v2")

# 生产构建后由 FastAPI 同时提供前端页面，便于通过同一个公网地址访问。
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "public-site"
if FRONTEND_DIST.is_dir():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/", include_in_schema=False)
    async def frontend_index():
        return FileResponse(FRONTEND_DIST / "index.html")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def frontend_spa(full_path: str):
        if full_path == "api" or full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        candidate = FRONTEND_DIST / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
