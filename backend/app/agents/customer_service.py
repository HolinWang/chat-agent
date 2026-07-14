from __future__ import annotations

import re

from ..core.context import build_context_snapshot, update_session_context
from ..core.fine_tuning import get_fine_tuning_note
from ..core.prompt import get_customer_service_prompt
from ..knowledge.rag import search_policy
from ..tools.logistics import get_logistics_info
from ..tools.order import get_order_info
from ..tools.analysis_tool import run_analysis, generate_export_text


def detect_intent(message: str) -> str:
    text = message.lower()
    if any(keyword in text for keyword in ["分析", "统计", "流水数据", "报表", "汇总", "数据概览"]):
        return "analysis"
    if any(keyword in text for keyword in ["导出", "下载", "csv", "json"]):
        return "export"
    if any(keyword in text for keyword in ["导入", "上传", "文件"]):
        return "import"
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
        return f"根据客服政策，{snippet}", intent, sources, debug

    if intent == "order":
        if not order_id:
            return "请提供订单号，我才能帮你查询订单状态。", intent, sources, debug
        order = get_order_info(order_id)
        debug["function_calling"] = f"调用 get_order_info({order_id})"
        if not order["found"]:
            return f"没有找到订单号 {order_id} 的记录，请你再确认一下。", intent, sources, debug
        return (
            f"订单 {order_id} 当前状态是{order['status']}，承运方为{order['shipment']}。",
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
            f"订单 {order_id} 目前由{info['shipment']}配送，运单号 {info['tracking']}，"
            f"当前状态{info['current_status']}，预计 {info['eta']} 送达。",
            intent,
            sources,
            debug,
        )

    if intent == "analysis":
        analysis_data = run_analysis()
        debug["function_calling"] = "调用 run_analysis()"
        dist_text = "、".join(
            f"{d['intent']} {d['percentage']}%"
            for d in analysis_data["intent_distribution"]
        )
        top_policies = "、".join(p["topic"] for p in analysis_data["top_policies"][:3])
        answer = (
            f"客服流水数据分析结果：\n"
            f"• 总会话数：{analysis_data['total_conversations']}\n"
            f"• 总消息数：{analysis_data['total_messages']}\n"
            f"• 平均响应时间：{analysis_data['avg_response_time']}\n"
            f"• 意图分布：{dist_text}\n"
            f"• 热门政策：{top_policies}\n"
            f"• 热门订单：{', '.join(analysis_data['popular_order_ids'])}"
        )
        return answer, intent, sources, debug, analysis_data

    if intent == "export":
        text = generate_export_text(payload.message)
        debug["function_calling"] = "调用 generate_export()"
        answer = f"导出数据准备就绪，请在下方选择导出格式：\n{text}"
        return answer, intent, sources, debug

    if intent == "import":
        debug["function_calling"] = "触发文件导入"
        answer = "请在下方点击按钮选择文件上传，支持 JSON 和 CSV 格式的会话数据导入。"
        return answer, intent, sources, debug

    return (
        "你好，我可以帮你查询订单、物流和退换货政策。请直接告诉我你的问题。",
        intent,
        sources,
        debug,
    )
