"""接口自动化测试：使用临时 SQLite 库，不污染演示数据。"""

import os
import tempfile

_TEST_DB = os.path.join(tempfile.gettempdir(), "career_ai_pytest.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)

os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB}"
os.environ["AI_MODE"] = "mock"
os.environ["AUTH_SECRET"] = "pytest-secret-123456789012345678901234567890"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.auth import get_current_user  # noqa: E402
from app.database import SessionLocal, init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402


@pytest.fixture(scope="module")
def client():
    init_db()
    db = SessionLocal()
    user = User(phone="13800000000", password_hash="test")
    db.add(user)
    db.commit()
    db.refresh(user)
    app.dependency_overrides[get_current_user] = lambda: user
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    db.delete(user)
    db.commit()
    db.close()


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["ai_mode"] == "mock"


def test_career_plan(client):
    response = client.post(
        "/api/career/plan",
        json={
            "major": "人工智能",
            "grade": "大三",
            "interests": "计算机视觉",
            "skills": ["Python", "PyTorch"],
            "target": "视觉算法工程师",
        },
    )
    assert response.status_code == 200
    assert response.headers["X-AI-Source"] == "mock"
    data = response.json()
    for key in ("direction", "roles", "skill_priorities", "roadmap", "advice"):
        assert key in data
    assert "视觉算法工程师" in data["direction"]


def test_skills_analyze(client):
    response = client.post(
        "/api/skills/analyze",
        json={
            "target": "算法工程师",
            "skills": [
                {"name": "Python", "score": 85},
                {"name": "深度学习", "score": 55},
            ],
        },
    )
    assert response.status_code == 200
    data = response.json()
    for key in ("summary", "strengths", "gaps", "suggestions"):
        assert key in data
    assert "2 项技能" in data["summary"]


def test_resume_flow(client):
    generated = client.post(
        "/api/resume/generate",
        json={
            "name": "张同学",
            "phone": "13800000000",
            "email": "zhang@example.com",
            "education": "某大学 人工智能 本科",
            "target": "算法工程师",
            "skills": ["Python"],
            "projects": "图像分类课程项目，本人负责模型训练",
        },
    )
    assert generated.status_code == 200
    data = generated.json()
    assert "未虚构" in data["notice"]
    assert "张同学" in data["content"]

    saved = client.post(
        "/api/resume/save",
        json={
            "title": data["title"],
            "content": data["content"],
            "sections": data["sections"],
        },
    )
    assert saved.status_code == 200
    resume_id = saved.json()["id"]
    assert isinstance(resume_id, int)

    fetched = client.get(f"/api/resume/{resume_id}")
    assert fetched.status_code == 200
    assert fetched.json()["content"] == data["content"]


def test_interview_flow(client):
    started = client.post(
        "/api/interview/start",
        json={"target": "算法工程师", "level": "初级", "count": 3},
    )
    assert started.status_code == 200
    data = started.json()
    assert len(data["questions"]) == 3

    answered = client.post(
        "/api/interview/answer",
        json={
            "interview_id": data["interview_id"],
            "question": data["questions"][0],
            "answer": "我在项目中负责模型训练，首先清洗数据，然后调参，最终准确率达到 88%。",
        },
    )
    assert answered.status_code == 200
    feedback = answered.json()
    assert 0 <= feedback["score"] <= 100
    assert isinstance(feedback["strengths"], list)
    assert isinstance(feedback["improvements"], list)
    assert feedback["sample_answer"]


def test_not_found(client):
    assert client.get("/api/resume/999999").status_code == 404
    response = client.post(
        "/api/interview/answer",
        json={"interview_id": 999999, "question": "问题", "answer": "回答"},
    )
    assert response.status_code == 404


def test_validation(client):
    response = client.post("/api/career/plan", json={"major": "", "grade": "大三"})
    assert response.status_code == 422
