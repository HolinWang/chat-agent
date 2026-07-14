from __future__ import annotations

import json
from collections.abc import Iterable
from typing import Any


def sse_event(event: dict[str, Any]) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


def text_chunks(text: str, size: int = 18) -> Iterable[str]:
    for index in range(0, len(text), size):
        yield text[index : index + size]


def tool_name_for_intent(intent: str) -> str | None:
    if intent == "policy":
        return "search_policy"
    if intent == "order":
        return "get_order_info"
    if intent == "logistics":
        return "get_logistics_info"
    if intent == "analysis":
        return "run_analysis"
    if intent == "export":
        return "generate_export"
    return None


def analysis_data_chunks(data: dict) -> list[dict]:
    chunks = [
        {"phase": "metrics", "total_conversations": data.get("total_conversations"),
         "total_messages": data.get("total_messages"),
         "avg_response_time": data.get("avg_response_time"),
         "popular_order_ids": data.get("popular_order_ids")},
        {"phase": "intent_distribution",
         "intent_distribution": data.get("intent_distribution")},
        {"phase": "timeline",
         "timeline": data.get("timeline")},
        {"phase": "top_policies",
         "top_policies": data.get("top_policies")},
    ]
    all_keys = set()
    cumulative = {}
    result = []
    for chunk in chunks:
        cumulative.update({k: v for k, v in chunk.items() if k != "phase"})
        result.append(dict(cumulative, phase=chunk["phase"]))
    return result
