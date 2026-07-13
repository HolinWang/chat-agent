from __future__ import annotations

import re

from ..core.context import build_context_snapshot, update_session_context
from ..core.fine_tuning import get_fine_tuning_note
from ..core.prompt import get_customer_service_prompt
from ..knowledge.rag import search_policy
from ..tools.logistics import get_logistics_info
from ..tools.order import get_order_info


def detect_intent(message: str) -> str:
    text = message.lower()
    if any(keyword in text for keyword in ["退货", "退款", "换货", "运费", "保修", "发票", "地址"]):
        return "policy"
    if any(keyword in text for keyword in ["物流", "快递", "到哪", "派送", "运单"]):
        return "logistics"
    if any(keyword in text for keyword in ["订单", "下单", "支付", "支付状态"]):
        return "order"
    return "chat"


def extract_order_id(message: str, remembered_order_id: str | None = None) -> str | None:
    match = re.search(r"\d{4,}", message)
    if match:
        return match.group(0)
    return remembered_order_id


def handle_customer_service(payload, session_state):
    intent = detect_intent(payload.message)
    sources: list[str] = []
    order_id = extract_order_id(payload.message, session_state.last_order_id)
    prompt = get_customer_service_prompt()
    debug = {
        "prompt": prompt,
        "context": build_context_snapshot(session_state),
        "harness": "等待 Harness 包装处理。",
        "rag": "本轮未调用 RAG。",
        "function_calling": "本轮未调用业务工具。",
        "agent": f"识别意图为 {intent}，并选择对应能力。",
        "fine_tuning": get_fine_tuning_note(),
    }

    if order_id:
        session_state.last_order_id = order_id
    session_state.last_intent = intent
    update_session_context(payload.session_id, session_state)
    debug["context"] = build_context_snapshot(session_state)

    if intent == "policy":
        docs = search_policy(payload.message)
        sources = [doc.title for doc in docs]
        snippet = "；".join(doc.content for doc in docs[:2])
        debug["rag"] = f"检索政策和常见问题文档：{', '.join(sources)}"
        return f"{prompt}\n{debug['context']}\n根据客服政策，{snippet}", intent, sources, debug

    if intent == "order":
        if not order_id:
            return "请提供订单号，我才能帮你查询订单状态。", intent, sources, debug
        order = get_order_info(order_id)
        debug["function_calling"] = f"调用 get_order_info({order_id})"
        if not order["found"]:
            return f"没有找到订单号 {order_id} 的记录，请你再确认一下。", intent, sources, debug
        return (
            f"{prompt}\n{debug['context']}\n订单 {order_id} 当前状态是{order['status']}，承运方为{order['shipment']}。",
            intent,
            sources,
            debug,
        )

    if intent == "logistics":
        if not order_id:
            return "请提供订单号，我才能帮你查询物流状态。", intent, sources, debug
        info = get_logistics_info(order_id)
        debug["function_calling"] = f"调用 get_logistics_info({order_id})"
        if not info["found"]:
            return f"没有找到订单号 {order_id} 的物流信息。", intent, sources, debug
        return (
            f"{prompt}\n{debug['context']}\n订单 {order_id} 目前由{info['shipment']}配送，运单号 {info['tracking']}，当前状态{info['current_status']}，预计 {info['eta']} 送达。",
            intent,
            sources,
            debug,
        )

    return (
        f"{prompt}\n{debug['context']}\n你好，我可以帮你查询订单、物流和退换货政策。请直接告诉我你的问题。",
        intent,
        sources,
        debug,
    )
