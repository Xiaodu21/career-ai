# 职航 AI｜大学生智能职业发展与面试指导平台

一个**可直接运行**的 Vue 3 + FastAPI + SQLite 工程。默认 `AI_MODE=mock`，不配置任何 API Key 即可演示完整流程；配置 DeepSeek 等 OpenAI 兼容服务后可切换真实大模型。

## 0. 项目结构

```
career-ai/
├── backend/                  # FastAPI 后端
│   ├── app/
│   │   ├── main.py           # 应用入口、CORS、路由注册、启动时建表
│   │   ├── config.py         # 环境变量配置
│   │   ├── database.py       # SQLAlchemy 引擎与会话
│   │   ├── models.py         # Resume / Interview / InterviewAnswer 数据表
│   │   ├── schemas.py        # Pydantic 请求与响应校验
│   │   ├── ai_service.py     # 统一 AI 层：Mock 与真实模型、结构化解析、降级
│   │   ├── services.py       # 业务服务层
│   │   └── routers/          # 8 个 API 路由
│   ├── tests/test_api.py     # 接口自动化测试
│   ├── requirements.txt
│   ├── .env.example
│   └── career_ai.db          # 启动后自动生成
├── frontend/                 # Vue 3 前端
│   └── src/
│       ├── api.js            # Axios 封装
│       ├── router/           # 路由
│       ├── layouts/          # 主布局
│       ├── styles/           # 全局样式
│       └── views/            # 工作台、职业规划、能力画像、简历、面试
├── docs/                     # 数据库设计、测试方案、分工方案
├── API_CONTRACT.md           # 接口约定
├── ARCHITECTURE.md           # 总体设计
└── DEPLOYMENT.md             # 部署说明
```

## 1. 技术架构
- 前端：Vue 3、Vite、Vue Router、Element Plus、ECharts、Axios
- 后端：Python 3.10+、FastAPI、SQLAlchemy、Pydantic
- 数据库：SQLite（自动创建 `career_ai.db`）
- AI：OpenAI 兼容接口（DeepSeek / Qwen 等），默认 Mock 模式

## 2. 两人分工
### A：AI / 后端负责人
负责 `backend/`：FastAPI 接口与数据校验、AI Prompt 与 JSON 解析、SQLite 模型与记录保存、后端测试、部署配置。

### B：前端 / 产品负责人
负责 `frontend/`：页面布局与交互、四个核心页面、ECharts 图表与响应式样式、演示流程与用户反馈。

详细到每天的安排见 [`docs/TEAM_PLAN.md`](./docs/TEAM_PLAN.md)。

## 3. 环境要求
- Node.js 18+
- Python 3.10+
- VS Code 打开 `frontend/`，PyCharm 打开 `backend/`

## 4. 启动后端
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows CMD:        .venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env        # Linux/Mac: cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
接口文档：http://127.0.0.1:8000/docs

## 5. 启动前端
```bash
cd frontend
npm install
npm run dev
```
访问：http://localhost:5173

> 如 npm 默认源无法安装，可改用：`npm install --registry=https://registry.npmjs.org`

## 6. 接入真实模型
编辑 `backend/.env`：
```env
AI_MODE=api
AI_BASE_URL=https://api.deepseek.com
AI_API_KEY=你的密钥
AI_MODEL=deepseek-chat
```
Qwen 等兼容服务按服务商文档修改 `AI_BASE_URL`、`AI_MODEL`。密钥只放后端 `.env`，不要放进前端，也不要提交 Git。真实模型调用失败时会自动降级为 Mock，并在响应头 `X-AI-Source: mock` 标记。

## 7. 五天开发计划
| 天数 | 任务 | 验收结果 |
|---|---|---|
| Day 1 | 环境、导航、接口约定、数据库 | 前后端启动，Swagger 可访问 |
| Day 2 | 职业规划、能力分析 | 两个模块可提交并显示 AI 结果 |
| Day 3 | 简历生成与保存 | 能生成、编辑、保存、回读简历 |
| Day 4 | 模拟面试 | 能生成问题、逐题作答、获得反馈 |
| Day 5 | 联调、测试、部署、材料 | 测试记录、演示视频、答辩 PPT |

## 8. MVP 范围与边界
已实现学生端四项核心能力：**职业规划、能力画像、简历生成、文字模拟面试**。

以下为后续迭代，不在本 MVP 中承诺：**电话/视频实时面试、企业端、教师端、全网招聘爬虫、复杂人岗推荐**。AI 输出仅作辅助建议；简历内容必须由用户提供并确认，系统不虚构经历、技能、证书或量化成果。

## 9. API 一览
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康检查 |
| POST | `/api/career/plan` | 生成职业规划 |
| POST | `/api/skills/analyze` | 能力分析 |
| POST | `/api/resume/generate` | 生成简历 |
| POST | `/api/resume/save` | 保存简历 |
| GET | `/api/resume/{resume_id}` | 读取简历 |
| POST | `/api/interview/start` | 创建模拟面试 |
| POST | `/api/interview/answer` | 提交回答并评价 |

完整字段见 [`API_CONTRACT.md`](./API_CONTRACT.md)。

## 10. 数据库
启动后端时自动创建 `backend/career_ai.db`：`resumes`、`interviews`、`interview_answers`。表结构见 [`docs/DATABASE.md`](./docs/DATABASE.md)。

## 11. 测试
```bash
cd backend
pytest tests/test_api.py -v
```
测试方案与手工用例见 [`docs/TEST_PLAN.md`](./docs/TEST_PLAN.md)。

## 12. 重要提醒
这是课程 / 毕业设计的 MVP 工程。上线前请补充登录鉴权、访问频率限制、隐私政策、敏感信息保护与真实用户测试。不要把 `.env`、API Key 或真实用户隐私提交到公开仓库。
