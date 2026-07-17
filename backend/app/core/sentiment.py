from __future__ import annotations

from .llm import _call_chat_api

SENTIMENT_PROMPT = """分析以下用户消息的情绪，仅返回一个英文词：

- positive：满意、开心、感谢、赞扬
- neutral：普通询问、中性表达
- frustrated：不满、抱怨、失望
- angry：愤怒、威胁、投诉升级
- urgent：紧急求助、时间敏感

不要解释，不要标点。"""


def detect_sentiment(message: str) -> str:
    """用 LLM 检测用户情绪，失败时返回 neutral。"""
    try:
        result = _call_chat_api(
            messages=[
                {"role": "system", "content": SENTIMENT_PROMPT},
                {"role": "user", "content": message},
            ],
            max_tokens=10,
            temperature=0.1,
        )
        result = result.strip().lower()
        valid = {"positive", "neutral", "frustrated", "angry", "urgent"}
        if result in valid:
            return result
    except Exception as e:
        print(f"[Sentiment] 分析失败: {e}")

    # fallback: keyword-based
    text = message.lower()
    if any(w in text for w in ["谢谢", "满意", "很好", "不错", "棒"]):
        return "positive"
    if any(w in text for w in ["投诉", "差评", "赔偿", "起诉", "举报", "315", "曝", "媒体"]):
        return "angry"
    if any(w in text for w in ["慢", "不好", "失望", "退款", "没收到", "骗", "坑"]):
        return "frustrated"
    if any(w in text for w in ["急", "马上", "赶紧", "尽快", "加急", "今天", "明天"]):
        return "urgent"
    return "neutral"
