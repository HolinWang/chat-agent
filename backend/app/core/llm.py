from __future__ import annotations

import os
from typing import Any

import httpx

DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_MODEL = "qwen-plus"
REQUEST_TIMEOUT = 30.0


def _call_chat_api(
    messages: list[dict[str, str]],
    model: str = DEFAULT_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 1024,
) -> str:
    """通过 httpx 直接调用 DashScope OpenAI 兼容接口。"""
    api_key = os.environ.get("ALI_AI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ALI_AI_API_KEY 未设置，请在 .env 文件或环境变量中配置阿里云百炼 API Key。"
        )

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        resp = client.post(
            f"{DASHSCOPE_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"] or ""


# ── 通用对话接口 ──────────────────────────────────────────


def chat(
    messages: list[dict[str, str]],
    model: str = DEFAULT_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 1024,
    **kwargs: Any,
) -> str:
    """通用对话接口，返回模型回复文本。"""
    return _call_chat_api(
        messages=messages,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
    )


# ── 意图识别 ──────────────────────────────────────────────

INTENT_SYSTEM_PROMPT = """你是一个电商客服意图识别器。请根据用户消息，从以下类别中选择最合适的意图，**仅返回一个英文词**：

- policy：退换货、退款、运费、保修、发票、地址等政策问题
- order：查询订单状态、支付状态等
- logistics：查询物流、快递、配送进度等
- analysis：分析流水数据、统计数据、汇总报表等
- export：导出数据（CSV、JSON 等）
- import：导入数据、上传文件
- chat：问候、闲聊、或其他不属于以上类别的

不要解释，不要标点，不要多余内容。"""


def detect_intent(message: str) -> str:
    """用 LLM 识别用户意图，失败时回退到关键字匹配。"""
    try:
        result = _call_chat_api(
            messages=[
                {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
            max_tokens=20,
            temperature=0.1,
        )
        result = result.strip().lower()
        valid_intents = {"policy", "order", "logistics", "analysis", "export", "import", "chat"}
        if result in valid_intents:
            return result
    except Exception as e:
        print(f"[LLM] detect_intent 调用失败，回退关键字匹配: {e}")

    # fallback: keyword matching
    text = message.lower()
    if any(kw in text for kw in ["分析", "统计", "流水数据", "报表", "汇总", "数据概览"]):
        return "analysis"
    if any(kw in text for kw in ["导出", "下载", "csv", "json"]):
        return "export"
    if any(kw in text for kw in ["导入", "上传", "文件"]):
        return "import"
    if any(kw in text for kw in ["退货", "退款", "换货", "运费", "保修", "发票", "地址"]):
        return "policy"
    if any(kw in text for kw in ["物流", "快递", "到哪", "派送", "运单"]):
        return "logistics"
    if any(kw in text for kw in ["订单", "下单", "支付", "支付状态"]):
        return "order"
    return "chat"


# ── 回复生成 ──────────────────────────────────────────────


def generate_response(
    user_message: str,
    intent: str,
    tool_result: str | None = None,
    policy_snippets: str | None = None,
    context_snapshot: str | None = None,
) -> str:
    """用 LLM 生成自然回复，失败时返回空字符串供调用方兜底。"""
    context_parts = []
    if intent:
        context_parts.append(f"识别意图：{intent}")
    if tool_result:
        context_parts.append(f"工具查询结果：{tool_result}")
    if policy_snippets:
        context_parts.append(f"相关政策信息：{policy_snippets}")
    if context_snapshot:
        context_parts.append(f"会话上下文：{context_snapshot}")

    system_prompt = (
        "你是XX电商的专业客服，语气亲切、专业、简洁。"
        "根据用户消息和已获取的上下文/工具结果，生成自然且有帮助的回复。"
        "不要编造未提供的信息。回复用中文。"
    )

    try:
        return _call_chat_api(
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"用户消息：{user_message}\n\n" + "\n".join(context_parts),
                },
            ],
            temperature=0.5,
            max_tokens=512,
        )
    except Exception as e:
        print(f"[LLM] generate_response 调用失败: {e}")
        return ""
