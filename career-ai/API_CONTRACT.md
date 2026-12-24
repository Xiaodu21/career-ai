# API 接口约定

统一前缀：`/api`，请求与响应均使用 JSON，字符集 UTF-8。

## POST /career/plan
请求：
```json
{
  "major": "人工智能",
  "grade": "大三",
  "interests": "计算机视觉、AIGC",
  "skills": ["Python", "PyTorch"],
  "target": "视觉算法工程师"
}
```
响应：`{ "direction": "...", "roles": [], "skill_priorities": [], "roadmap": [], "advice": "..." }`

## POST /skills/analyze
请求：
```json
{
  "target": "视觉算法工程师",
  "skills": [{"name":"Python","score":80},{"name":"深度学习","score":65}]
}
```
响应：`{ "summary": "...", "strengths": [], "gaps": [], "suggestions": [] }`

## POST /resume/generate
请求：
```json
{
  "name": "张同学",
  "phone": "",
  "email": "",
  "education": "某大学 人工智能 本科",
  "target": "算法工程师",
  "skills": ["Python", "PyTorch"],
  "projects": "项目名称、本人职责、技术方案、真实结果"
}
```
响应：`{ "title": "...", "content": "...", "sections": {...}, "notice": "..." }`

## POST /resume/save
请求：`{ "title": "...", "content": "...", "sections": {} }`
响应：`{ "id": 1, "message": "saved" }`

## GET /resume/{resume_id}
响应：保存的简历记录。

## POST /interview/start
请求：`{ "target": "算法工程师", "level": "初级", "count": 5 }`
响应：`{ "interview_id": 1, "questions": ["..."] }`

## POST /interview/answer
请求：`{ "interview_id": 1, "question": "...", "answer": "..." }`
响应：`{ "score": 80, "strengths": [], "improvements": [], "sample_answer": "...", "overall": "..." }`
