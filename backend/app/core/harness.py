from __future__ import annotations

from dataclasses import dataclass

from .context import get_session_state


@dataclass
class HarnessResult:
    answer: str
    intent: str
    sources: list[str]
    debug: dict[str, str | list[str]]
    analysis_data: dict | None = None
    actions: list[dict] | None = None


CACHE: dict[str, HarnessResult] = {}


def _cache_key(message: str, session_id: str | None) -> str:
    return f"{session_id or 'default-session'}::{message.strip().lower()}"


def _security_check(message: str) -> None:
    blocked_terms = ["诈骗", "木马", "银行卡密码"]
    if any(term in message for term in blocked_terms):
        raise ValueError("输入内容包含不允许的敏感信息。")


def process_request(payload, handler):
    try:
        _security_check(payload.message)
        cache_key = _cache_key(payload.message, payload.session_id)
        if cache_key in CACHE:
            cached = CACHE[cache_key]
            cached.debug["harness"] = "命中缓存，直接返回上一次结果。"
            return cached

        session_state = get_session_state(payload.session_id, payload.user_id)
        handler_result = handler(payload, session_state)
        if len(handler_result) == 5:
            answer_text, intent, sources, debug, analysis_data = handler_result
        else:
            answer_text, intent, sources, debug = handler_result
            analysis_data = None
        debug["harness"] = "完成安全检查、路由、缓存写入和错误兜底。"
        result = HarnessResult(answer=answer_text, intent=intent, sources=sources, debug=debug, analysis_data=analysis_data, actions=_compute_actions(intent))
        CACHE[cache_key] = result
        return result
    except ValueError as error:
        return HarnessResult(
            answer=str(error),
            intent="blocked",
            sources=[],
            debug={"harness": "安全检查拦截输入。"},
        )
    except Exception:
        return HarnessResult(
            answer="服务暂时不可用，请稍后再试。",
            intent="error",
            sources=[],
            debug={"harness": "出现未预期异常，已返回兜底话术。"},
        )


def _compute_actions(intent: str) -> list[dict] | None:
    if intent == "analysis":
        return [
            {"label": "查看完整分析", "type": "analysis", "icon": "chart"},
        ]
    if intent == "export":
        return [
            {"label": "导出 JSON", "type": "export_json", "icon": "download"},
            {"label": "导出 CSV", "type": "export_csv", "icon": "download"},
        ]
    if intent == "import":
        return [
            {"label": "上传文件", "type": "import", "icon": "upload"},
        ]
    if intent == "chat":
        return [
            {"label": "分析流水数据", "type": "analysis", "icon": "chart"},
            {"label": "导出会话记录", "type": "export_json", "icon": "download"},
        ]
    return None
