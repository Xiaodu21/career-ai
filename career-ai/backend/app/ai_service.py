"""统一 AI 服务层。

- mock 模式：基于用户输入生成确定性的结构化结果，无需密钥即可演示全部流程。
- api 模式：调用 OpenAI 兼容接口（DeepSeek / Qwen 等），强制结构化 JSON；
  调用失败或结构不合法时自动降级到 mock，并通过返回值告知上层。
"""

import json
import logging
import re
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)

# 每个任务约定好的输出字段与类型，用于校验真实模型返回值。
TASK_SCHEMA: dict[str, dict[str, type]] = {
    "career_plan": {
        "direction": str,
        "roles": list,
        "skill_priorities": list,
        "roadmap": list,
        "advice": str,
    },
    "skills_analyze": {
        "summary": str,
        "strengths": list,
        "gaps": list,
        "suggestions": list,
    },
    "resume_generate": {
        "title": str,
        "content": str,
        "sections": dict,
        "notice": str,
    },
    "interview_questions": {
        "questions": list,
    },
    "interview_feedback": {
        "score": int,
        "strengths": list,
        "improvements": list,
        "sample_answer": str,
        "overall": str,
    },
}

SYSTEM_PROMPTS: dict[str, str] = {
    "career_plan": (
        "你是资深大学生职业规划师。只输出一个 JSON 对象，不要输出任何解释文字或 Markdown 代码块。"
        "字段固定为：direction(字符串), roles(字符串数组), skill_priorities(字符串数组), "
        "roadmap(字符串数组), advice(字符串)。全部使用中文，内容必须基于用户提供的专业、年级、"
        "兴趣、技能和目标岗位，不要编造用户的经历或成果，给出可落地的行动建议。"
    ),
    "skills_analyze": (
        "你是能力评估专家。只输出一个 JSON 对象，不要输出任何解释文字或 Markdown 代码块。"
        "字段固定为：summary(字符串), strengths(字符串数组), gaps(字符串数组), "
        "suggestions(字符串数组)。全部使用中文。只能依据用户录入的技能名称与 0-100 自评分数分析，"
        "明确说明这是自评而非客观测评，不要虚构未提供的能力。"
    ),
    "resume_generate": (
        "你是简历撰写助手。只输出一个 JSON 对象，不要输出任何解释文字或 Markdown 代码块。"
        "字段固定为：title(字符串), content(字符串), sections(对象，键为栏目名、值为字符串数组), "
        "notice(字符串)。全部使用中文。严格只使用用户提供的姓名、联系方式、教育背景、目标岗位、"
        "技能和项目信息组织简历；缺失信息用“待补充”标注。严禁虚构任何经历、技能、证书、"
        "量化成果或联系方式。notice 中提醒用户核对并补充真实内容。"
    ),
    "interview_questions": (
        "你是资深面试官。只输出一个 JSON 对象，不要输出任何解释文字或 Markdown 代码块。"
        "字段固定为：questions(字符串数组)。全部使用中文。根据用户给出的目标岗位和难度，"
        "生成指定数量的面试问题，包含专业性深度问题和通用行为问题，贴近真实面试场景，"
        "问题要有针对性且互不重复。"
    ),
    "interview_feedback": (
        "你是面试反馈专家。只输出一个 JSON 对象，不要输出任何解释文字或 Markdown 代码块。"
        "字段固定为：score(0-100 的整数), strengths(字符串数组), improvements(字符串数组), "
        "sample_answer(字符串), overall(字符串)。全部使用中文。根据用户的问题和回答给出"
        "具体、诚实的评价与改进建议；sample_answer 必须标明是参考思路并要求用户结合真实经历改写，"
        "不要替用户编造经历。"
    ),
}


def _extract_json(text: str) -> dict[str, Any]:
    """从模型输出中提取 JSON 对象，兼容 Markdown 代码块包裹。"""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("模型输出中未找到 JSON 对象")
    data = json.loads(cleaned[start : end + 1])
    if not isinstance(data, dict):
        raise ValueError("模型输出不是 JSON 对象")
    return data


# ----------------------------- Mock 生成器 -----------------------------


def _mock_career_plan(payload: dict[str, Any]) -> dict[str, Any]:
    major = str(payload.get("major") or "本专业").strip()
    grade = str(payload.get("grade") or "在校期间").strip()
    interests = str(payload.get("interests") or "").strip()
    target = str(payload.get("target") or "目标岗位").strip()
    skills = [str(s).strip() for s in (payload.get("skills") or []) if str(s).strip()]
    interest_text = interests or "暂未填写，建议结合专业课与实习进一步明确"
    skill_text = "、".join(skills[:4]) if skills else "Python、SQL、一门主流框架"

    return {
        "direction": (
            f"结合{major}背景与兴趣方向（{interest_text}），建议把「{target}」作为近期主线，"
            "采用“专业基础 → 项目实战 → 岗位对标”三段式路径推进。"
        ),
        "roles": [
            f"{target}（实习 / 初级）",
            f"{target}相关技术岗（如数据、算法实现、工程开发）",
            "同赛道可迁移岗位（如产品支持、技术文档、运营分析）",
        ],
        "skill_priorities": [
            "专业核心课：数据结构、算法、概率统计与一门编程语言",
            f"岗位硬技能：{skill_text}",
            "工程能力：Git、Linux、单元测试、项目部署与文档撰写",
            "实战作品：完成 2 个可展示的端到端项目并写好复盘",
            "通用能力：沟通表达、协作、结构化思考与简历呈现",
        ],
        "roadmap": [
            "第 1-2 周：收集 3-5 条真实岗位 JD，拆解技能要求并建立学习台账",
            "第 3-6 周：按技能优先级学习，每周产出一个可运行的小成果",
            "第 7-10 周：完成 1-2 个完整项目，整理代码与说明文档",
            "第 11-12 周：刷题、模拟面试并针对性投递实习",
        ],
        "advice": (
            f"你已录入 {len(skills)} 项技能。{grade}阶段最重要的是尽早开始项目积累；"
            "建议先对照真实 JD 做差距分析，再按上表逐项补齐，避免只学不练。"
        ),
    }


def _skill_pairs(payload: dict[str, Any]) -> list[tuple[str, int]]:
    """兼容 dict 与 Pydantic 模型两种输入形态。"""
    pairs: list[tuple[str, int]] = []
    for item in payload.get("skills") or []:
        if isinstance(item, dict):
            name = str(item.get("name") or "").strip()
            raw_score = item.get("score", 0)
        else:
            name = str(getattr(item, "name", "") or "").strip()
            raw_score = getattr(item, "score", 0)
        try:
            score = max(0, min(100, int(raw_score)))
        except (TypeError, ValueError):
            score = 0
        if name:
            pairs.append((name, score))
    return pairs


def _mock_skills_analyze(payload: dict[str, Any]) -> dict[str, Any]:
    target = str(payload.get("target") or "目标岗位").strip()
    pairs = _skill_pairs(payload)

    if not pairs:
        return {
            "summary": "尚未录入技能自评。请先添加至少一项技能及 0-100 的分数，再生成能力画像。",
            "strengths": [],
            "gaps": ["缺少技能数据，暂时无法判断短板"],
            "suggestions": ["建议从专业核心课和目标岗位 JD 中挑选 5-8 项技能录入自评"],
        }

    avg = sum(score for _, score in pairs) / len(pairs)
    level = "较好" if avg >= 75 else "中等" if avg >= 60 else "起步"
    strong = sorted([p for p in pairs if p[1] >= 75], key=lambda x: -x[1])
    weak = sorted([p for p in pairs if p[1] < 60], key=lambda x: x[1])
    middle = [p for p in pairs if 60 <= p[1] < 75]

    strengths = [
        f"{name}（{score} 分）：已具备较好基础，可作为简历与面试中的主打能力。"
        for name, score in strong[:5]
    ] or ["暂时没有 75 分以上的技能，建议先集中突破 1-2 项核心技能。"]

    gaps = [
        f"{name}（{score} 分）：距离独立应用仍有差距，建议列为优先提升项。"
        for name, score in weak[:5]
    ] or ["各项自评均在 60 分以上，建议用真实项目检验应用能力，避免“会学不会用”。"]

    suggestions = [
        f"针对「{target}」岗位，优先补强上述短板技能，制定 4 周可验收的学习计划。",
        "用项目实操代替单纯看课：每学完一个技能，产出一个可展示的小作品。",
        "定期回到本页更新自评分数，观察变化趋势；分数由你填写，系统不会自行编造。",
    ]
    if middle:
        suggestions.append(
            f"「{middle[0][0]}」处于中间水平，投入少量时间即可提升到优势区间。"
        )

    return {
        "summary": (
            f"你共录入 {len(pairs)} 项技能，平均自评 {avg:.0f} 分，整体处于{level}水平。"
            "以下分析仅基于你填写的数据，不代表客观测评结果。"
        ),
        "strengths": strengths,
        "gaps": gaps,
        "suggestions": suggestions,
    }


def _mock_resume_generate(payload: dict[str, Any]) -> dict[str, Any]:
    name = str(payload.get("name") or "同学").strip()
    phone = str(payload.get("phone") or "").strip()
    email = str(payload.get("email") or "").strip()
    education = str(payload.get("education") or "").strip()
    target = str(payload.get("target") or "").strip()
    skills = [str(s).strip() for s in (payload.get("skills") or []) if str(s).strip()]
    projects = str(payload.get("projects") or "").strip()

    def fill(value: str, placeholder: str = "（待补充）") -> str:
        return value or placeholder

    basic = [f"姓名：{name}", f"电话：{fill(phone)}", f"邮箱：{fill(email)}"]
    sections: dict[str, Any] = {
        "基本信息": basic,
        "教育背景": [fill(education, "（请填写学校、专业、学历与时间）")],
        "求职意向": [fill(target, "（请填写目标岗位）")],
        "技能清单": skills if skills else ["（待补充）"],
        "项目经历": [
            fill(projects, "（请填写真实项目名称、本人职责、技术方案与结果）")
        ],
    }
    content = "\n".join(
        [
            f"{name} · {fill(target, '求职简历')}",
            "",
            "【基本信息】",
            *basic,
            "",
            "【教育背景】",
            *sections["教育背景"],
            "",
            "【求职意向】",
            *sections["求职意向"],
            "",
            "【技能清单】",
            *[f"- {item}" for item in sections["技能清单"]],
            "",
            "【项目经历】",
            *sections["项目经历"],
        ]
    )
    return {
        "title": f"{name}的{fill(target, '求职')}简历",
        "content": content,
        "sections": sections,
        "notice": (
            "本简历仅根据你提供的信息整理，未虚构任何经历、技能、证书或量化成果。"
            "请逐项核对并补充真实内容；建议控制在 A4 一页内。"
        ),
    }


def _mock_interview_questions(payload: dict[str, Any]) -> dict[str, Any]:
    target = str(payload.get("target") or "目标岗位").strip()
    level = str(payload.get("level") or "初级").strip()
    try:
        count = max(1, min(20, int(payload.get("count", 5))))
    except (TypeError, ValueError):
        count = 5

    basic_pool = [
        f"请做一下自我介绍，重点说明你与「{target}」岗位相关的经历。",
        f"你为什么选择「{target}」这个方向？为此做了哪些准备？",
        "请介绍一个你参与过的项目：你的职责、遇到的难点，以及最后的结果。",
        "你最擅长的一项技能是什么？请讲清楚它的原理和适用场景。",
        "你如何保证自己交付的代码或成果的质量？请举例说明。",
        "如果需要在一周内学会一项陌生技术并完成任务，你会怎么安排？",
        "请举例说明你如何处理团队分歧或协作中的冲突。",
        "你未来一年的成长目标是什么？希望在这个岗位上获得什么？",
    ]
    advanced_pool = [
        f"在「{target}」方向，请描述一个你认为有技术深度的问题及你的解决思路。",
        "如果项目进度落后且需求临时变更，你会如何重新排定优先级？",
        "请说明一次你的方案被否决的经历，以及你后续如何调整。",
        "你如何评估一个技术方案的取舍？请结合真实项目说明。",
    ]
    extra_pool = [
        "请讲一次你主动学习并落地新技术的经历。",
        "你如何平衡工作节奏与长期学习？",
        "如果入职后发现工作内容与预期不同，你会怎么办？",
        "请说说你最近关注的一个行业趋势，以及它对你的岗位意味着什么。",
    ]
    pool = basic_pool + (advanced_pool if level in ("中级", "高级", "资深") else [])
    questions = pool[:count]
    index = 0
    while len(questions) < count:
        questions.append(extra_pool[index % len(extra_pool)])
        index += 1
    return {"questions": questions}


def _mock_interview_feedback(payload: dict[str, Any]) -> dict[str, Any]:
    question = str(payload.get("question") or "").strip()
    answer = str(payload.get("answer") or "").strip()
    length = len(answer)
    keywords = [
        "项目", "负责", "实现", "优化", "结果", "团队", "数据", "方案", "因为", "所以", "首先", "最后",
    ]
    hits = [word for word in keywords if word in answer]
    score = 45 + min(30, length // 15) + len(hits) * 2
    score = max(40, min(96, score))

    strengths: list[str] = []
    if length >= 120:
        strengths.append("回答较为完整，能够与问题保持对应，信息量充足。")
    if hits:
        strengths.append(
            "回答中体现了结构化表达与具体细节（如：" + "、".join(hits[:4]) + "）。"
        )
    if "项目" in answer or "负责" in answer:
        strengths.append("有具体项目或个人职责的描述，便于面试官判断实际能力。")
    if not strengths:
        strengths.append("已完成作答，建议进一步补充具体经历与细节。")

    improvements = [
        "建议使用 STAR 法则组织回答：情境(S)、任务(T)、行动(A)、结果(R)，并尽量给出量化数据。",
        "可补充你在其中的具体贡献、采用的技术方法，以及最终可验证的结果。",
    ]
    if length < 80:
        improvements.append("当前回答偏简短，建议扩展到 150 字左右，说明背景、做法与结果。")

    sample_answer = (
        "参考思路（请结合你的真实经历改写，切勿照搬）：\n"
        f"围绕「{question}」，可按“背景 → 我的职责 → 具体做法 → 结果数据 → 复盘收获”五步作答；"
        "重点突出你本人做了什么、解决了什么问题、带来了什么可验证的结果。"
    )
    level_text = (
        "优秀" if score >= 85 else "良好" if score >= 70 else "合格" if score >= 60 else "待提升"
    )
    return {
        "score": score,
        "strengths": strengths,
        "improvements": improvements,
        "sample_answer": sample_answer,
        "overall": (
            f"本次回答评分 {score} 分（{level_text}）。以上为 Mock 模式下的启发式反馈，"
            "正式面试请以真实面试官评价为准。"
        ),
    }


_MOCK_DISPATCH = {
    "career_plan": _mock_career_plan,
    "skills_analyze": _mock_skills_analyze,
    "resume_generate": _mock_resume_generate,
    "interview_questions": _mock_interview_questions,
    "interview_feedback": _mock_interview_feedback,
}


class AIService:
    """统一 AI 入口：真实模型优先，失败自动降级 Mock。"""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def complete(
        self, task: str, payload: dict[str, Any]
    ) -> tuple[dict[str, Any], bool]:
        """返回 (结构化结果, 是否使用了 Mock)。"""
        if self.settings.use_api:
            try:
                data = await self._call_api(task, payload)
                validated = self._validate(task, data)
                if validated is not None:
                    return self._normalize(task, validated), False
                logger.warning("AI 返回结构不符合约定，task=%s，已降级 Mock", task)
            except Exception as exc:  # noqa: BLE001 - 任何异常都不能中断演示流程
                logger.warning("AI 调用失败，降级 Mock，task=%s，原因=%s", task, exc)

        generator = _MOCK_DISPATCH[task]
        return generator(payload), True

    async def _call_api(self, task: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = self.settings.ai_base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.ai_api_key}",
            "Content-Type": "application/json",
        }
        body: dict[str, Any] = {
            "model": self.settings.ai_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPTS[task]},
                {
                    "role": "user",
                    "content": json.dumps(payload, ensure_ascii=False, default=str),
                },
            ],
            "temperature": 0.7,
            "response_format": {"type": "json_object"},
        }
        async with httpx.AsyncClient(timeout=self.settings.ai_timeout) as client:
            response = await client.post(url, headers=headers, json=body)
            if response.status_code == 400 and "response_format" in body:
                # 部分兼容服务不支持 response_format，去掉后重试一次。
                body.pop("response_format")
                response = await client.post(url, headers=headers, json=body)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
        return _extract_json(content)

    @staticmethod
    def _validate(task: str, data: dict[str, Any]) -> dict[str, Any] | None:
        schema = TASK_SCHEMA[task]
        for key, expected in schema.items():
            if key not in data:
                return None
            value = data[key]
            if expected is int:
                if isinstance(value, bool) or not isinstance(value, int):
                    return None
            elif not isinstance(value, expected):
                return None
        return data

    @staticmethod
    def _normalize(task: str, data: dict[str, Any]) -> dict[str, Any]:
        """只保留约定字段，避免模型返回的多余字段破坏接口契约。"""
        result: dict[str, Any] = {}
        for key, expected in TASK_SCHEMA[task].items():
            value = data[key]
            if expected is list:
                value = [str(item) for item in value]
            elif expected is str:
                value = str(value)
            elif expected is dict:
                value = {str(k): v for k, v in value.items()}
            elif expected is int:
                value = int(value)
            result[key] = value
        return result


_service: AIService | None = None


def get_ai_service() -> AIService:
    global _service
    if _service is None:
        _service = AIService()
    return _service
