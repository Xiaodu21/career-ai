# 数据库设计说明

## 1. 概览

| 项目 | 说明 |
|---|---|
| 数据库 | SQLite |
| 文件位置 | `backend/career_ai.db`（启动后端时自动创建，幂等） |
| 访问方式 | SQLAlchemy 2.0 ORM |
| 建表逻辑 | `app/database.py` 的 `init_db()`，在 FastAPI lifespan 中调用 |

MVP 只保存用户明确确认后的简历、面试过程与回答反馈，不采集非必要个人信息。

## 2. 表结构

### 2.1 `resumes` — 简历记录

| 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `id` | INTEGER | 主键、自增、索引 | 简历编号 |
| `title` | VARCHAR(200) | 非空 | 简历标题 |
| `content` | TEXT | 非空 | 用户确认/编辑后的简历全文 |
| `sections` | JSON | 非空 | 结构化栏目，键为栏目名、值为字符串数组 |
| `created_at` | DATETIME | 服务端默认当前时间 | 创建时间 |
| `updated_at` | DATETIME | 更新时自动刷新 | 更新时间 |

### 2.2 `interviews` — 模拟面试记录

| 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `id` | INTEGER | 主键、自增、索引 | 面试编号 |
| `target` | VARCHAR(200) | 非空 | 目标岗位 |
| `level` | VARCHAR(50) | 非空 | 难度（初级/中级/高级） |
| `questions` | JSON | 非空 | 本次生成的题目数组 |
| `created_at` | DATETIME | 服务端默认当前时间 | 创建时间 |

### 2.3 `interview_answers` — 面试回答与反馈

| 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `id` | INTEGER | 主键、自增 | 回答编号 |
| `interview_id` | INTEGER | 外键 → `interviews.id`、索引 | 所属面试 |
| `question` | TEXT | 非空 | 题目原文 |
| `answer` | TEXT | 非空 | 用户提交的回答 |
| `score` | INTEGER | 非空，默认 0 | 本题得分 0-100 |
| `strengths` | JSON | 非空 | 亮点数组 |
| `improvements` | JSON | 非空 | 改进建议数组 |
| `sample_answer` | TEXT | 非空 | 参考答案思路（标注需用户改写） |
| `overall` | TEXT | 非空 | 总体评价 |
| `created_at` | DATETIME | 服务端默认当前时间 | 提交时间 |

## 3. 关系

```
interviews (1) ──────< (N) interview_answers
resumes    独立表，保存用户确认后的简历
```

职业规划与能力画像为即时分析结果，不写入数据库（避免保存非必要个人信息）。

## 4. 数据原则

- 演示样例使用虚构姓名与联系方式，不写入真实用户隐私。
- 简历 `content` 与 `sections` 来自用户输入并经其确认/编辑，系统不虚构内容。
- 外键约束由 SQLite 默认开启；删除面试记录时需同步处理其回答记录。
- 部署到外网前需配置数据库备份与访问控制（见 `DEPLOYMENT.md`）。
