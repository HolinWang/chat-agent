from __future__ import annotations

import re

from ..core.context import build_context_snapshot, update_session_context, get_session_state
from ..core.fine_tuning import get_fine_tuning_note
from ..core.llm import detect_intent as llm_detect_intent, generate_response
from ..core.prompt import get_customer_service_prompt
from ..core.sentiment import detect_sentiment
from ..knowledge.rag import search_policy
from ..tools.logistics import get_logistics_info
from ..tools.order import get_order_info
from ..tools.analysis_tool import run_analysis, generate_export_text


def detect_intent(message: str) -> str:
    return llm_detect_intent(message)


def extract_order_id(message: str, remembered_order_id: str | None = None) -> str | None:
    match = re.search(r"\d{4,}", message)
    if match:
        return match.group(0)
    return remembered_order_id


SENTIMENT_TONE: dict[str, str] = {
    "angry": "用户情绪激动且不满，请先表示歉意和理解，语气格外安抚，不要辩解，优先解决问题。",
    "frustrated": "用户有些失望或不满，请表达理解共情，语气温和耐心。",
    "urgent": "用户时间紧迫，请简洁直接地给出最关键的信息和解决步骤。",
    "positive": "用户满意或友好，保持愉快的语气，可以适当热情。",
    "neutral": "语气亲切专业即可。",
}


def _follow_up_message(intent: str, sentiment: str) -> str:
    """根据意图和情绪生成主动推荐话术。"""
    if sentiment in ("angry", "frustrated"):
        return "请问还有其他需要我帮忙的吗？我会优先为您处理。"

    suggestions = {
        "policy": "您也可以发送具体订单号，我帮您查询退款、物流或售后进度。",
        "order": "如需修改地址、申请退款或了解物流进度，请随时告诉我。",
        "logistics": "如果需要催件或咨询其他订单，我可以继续协助您。",
        "analysis": "如需导出分析数据或查看具体政策趋势，我可以继续处理。",
        "export": "如需筛选特定时间段或意图类型的导出数据，请告诉我。",
        "chat": "您可以咨询订单、物流、退换货政策等任何问题。",
    }
    return suggestions.get(intent, "如有其他问题，随时告诉我。")


def _related_qa(intent: str) -> str | None:
    """根据用户意图推荐相关问题。"""
    qa = {
        "policy": "常见问题：退款时效是多久？退货运费谁承担？",
        "order": "常见问题：如何修改收货地址？如何取消订单？",
        "logistics": "常见问题：物流长时间不更新怎么办？拒收包裹如何退款？",
        "analysis": "试试：按时间范围筛选数据 / 导出会话分析报表",
        "export": "试试：导出最近7天会话数据 / 导出所有意图分布统计",
    }
    return qa.get(intent)


def handle_customer_service(payload, session_state):
    intent = detect_intent(payload.message)
    sentiment = detect_sentiment(payload.message)

    # 多轮对话：记录最近消息
    session_state.recent_messages.append(f"user: {payload.message}")
    if len(session_state.recent_messages) > 10:
        session_state.recent_messages = session_state.recent_messages[-10:]

    sources: list[str] = []
    order_id = extract_order_id(payload.message, session_state.last_order_id)
    prompt = get_customer_service_prompt()
    context_snapshot = build_context_snapshot(session_state)

    # 构造对话历史
    recent_history = "\n".join(session_state.recent_messages[-6:])

    debug = {
        "prompt": prompt,
        "context": context_snapshot,
        "sentiment": sentiment,
        "harness": "等待 Harness 包装处理。",
        "rag": "本轮未调用 RAG。",
        "function_calling": "本轮未调用业务工具。",
        "agent": f"识别意图为 {intent}，情绪 {sentiment}，并选择对应能力。",
        "fine_tuning": get_fine_tuning_note(),
    }

    if order_id:
        session_state.last_order_id = order_id
    session_state.last_intent = intent
    update_session_context(payload.session_id, session_state)
    context_snapshot = build_context_snapshot(session_state)
    debug["context"] = context_snapshot

    tone_instruction = SENTIMENT_TONE.get(sentiment, SENTIMENT_TONE["neutral"])

    # ── POLICY ──────────────────────────────────────────
    if intent == "policy":
        docs = search_policy(payload.message)
        sources = [f"{doc.title} (相关度 {doc.score:.2f})" for doc in docs]
        snippet = "\n---\n".join(
            f"[{doc.title}] {doc.content}" for doc in docs
        )
        debug["rag"] = f"语义检索返回 {len(docs)} 篇文档：{', '.join(s.get('title', '') for s in docs if isinstance(s, dict))}"

        llm_answer = generate_response(
            user_message=payload.message,
            intent=intent,
            tool_result=snippet,
            context_snapshot=f"{context_snapshot}\n对话历史：{recent_history}\n{tone_instruction}",
        )
        if llm_answer:
            follow_up = _follow_up_message(intent, sentiment)
            related = _related_qa(intent)
            if related:
                llm_answer += f"\n\n{follow_up}\n\n{related}"
            else:
                llm_answer += f"\n\n{follow_up}"
            session_state.recent_messages.append(f"assistant: {llm_answer[:100]}")
            return llm_answer, intent, sources, debug

        return f"根据客服政策，{snippet[:200]}", intent, sources, debug

    # ── ORDER ───────────────────────────────────────────
    if intent == "order":
        if not order_id:
            return "请提供订单号，我才能帮你查询订单状态。", intent, sources, debug
        order = get_order_info(order_id)
        debug["function_calling"] = f"调用 get_order_info({order_id})"
        if not order["found"]:
            return f"没有找到订单号 {order_id} 的记录，请你再确认一下。", intent, sources, debug

        tool_result = f"订单号：{order_id}，状态：{order['status']}，承运方：{order['shipment']}"
        llm_answer = generate_response(
            user_message=payload.message,
            intent=intent,
            tool_result=tool_result,
            context_snapshot=f"{context_snapshot}\n对话历史：{recent_history}\n{tone_instruction}",
        )
        if llm_answer:
            follow_up = _follow_up_message(intent, sentiment)
            related = _related_qa(intent)
            suffix = f"\n\n{follow_up}"
            if related:
                suffix += f"\n\n{related}"
            llm_answer += suffix
            session_state.recent_messages.append(f"assistant: {llm_answer[:100]}")
            return llm_answer, intent, sources, debug

        return (
            f"订单 {order_id} 当前状态是{order['status']}，承运方为{order['shipment']}。",
            intent, sources, debug,
        )

    # ── LOGISTICS ──────────────────────────────────────
    if intent == "logistics":
        if not order_id:
            return "请提供订单号，我才能帮你查询物流状态。", intent, sources, debug
        info = get_logistics_info(order_id)
        debug["function_calling"] = f"调用 get_logistics_info({order_id})"
        if not info["found"]:
            return f"没有找到订单号 {order_id} 的物流信息。", intent, sources, debug

        tool_result = (
            f"订单号：{order_id}，承运方：{info['shipment']}，"
            f"运单号：{info['tracking']}，状态：{info['current_status']}，预计送达：{info['eta']}"
        )
        llm_answer = generate_response(
            user_message=payload.message,
            intent=intent,
            tool_result=tool_result,
            context_snapshot=f"{context_snapshot}\n对话历史：{recent_history}\n{tone_instruction}",
        )
        if llm_answer:
            follow_up = _follow_up_message(intent, sentiment)
            related = _related_qa(intent)
            suffix = f"\n\n{follow_up}"
            if related:
                suffix += f"\n\n{related}"
            llm_answer += suffix
            session_state.recent_messages.append(f"assistant: {llm_answer[:100]}")
            return llm_answer, intent, sources, debug

        return (
            f"订单 {order_id} 目前由{info['shipment']}配送，运单号 {info['tracking']}，"
            f"当前状态{info['current_status']}，预计 {info['eta']} 送达。",
            intent, sources, debug,
        )

    # ── ANALYSIS ───────────────────────────────────────
    if intent == "analysis":
        analysis_data = run_analysis()
        debug["function_calling"] = "调用 run_analysis()"
        dist_text = "、".join(
            f"{d['intent']} {d['percentage']}%"
            for d in analysis_data["intent_distribution"]
        )
        top_policies = "、".join(p["topic"] for p in analysis_data["top_policies"][:3])

        tool_result = (
            f"总会话数：{analysis_data['total_conversations']}，"
            f"总消息数：{analysis_data['total_messages']}，"
            f"平均响应时间：{analysis_data['avg_response_time']}，"
            f"意图分布：{dist_text}，"
            f"热门政策：{top_policies}，"
            f"热门订单：{', '.join(analysis_data['popular_order_ids'])}"
        )
        llm_answer = generate_response(
            user_message=payload.message,
            intent=intent,
            tool_result=tool_result,
            context_snapshot=f"{context_snapshot}\n对话历史：{recent_history}",
        )
        if llm_answer:
            follow_up = _follow_up_message(intent, sentiment)
            llm_answer += f"\n\n{follow_up}"
            session_state.recent_messages.append(f"assistant: {llm_answer[:100]}")
            return llm_answer, intent, sources, debug, analysis_data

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

    # ── EXPORT ──────────────────────────────────────────
    if intent == "export":
        text = generate_export_text(payload.message)
        debug["function_calling"] = "调用 generate_export()"
        llm_answer = generate_response(
            user_message=payload.message,
            intent=intent,
            tool_result=text,
            context_snapshot=f"{context_snapshot}\n对话历史：{recent_history}",
        )
        if llm_answer:
            follow_up = _follow_up_message(intent, sentiment)
            llm_answer += f"\n\n{follow_up}"
            return llm_answer, intent, sources, debug

        answer = f"导出数据准备就绪，请在下方选择导出格式：\n{text}"
        return answer, intent, sources, debug

    # ── IMPORT ─────────────────────────────────────────
    if intent == "import":
        debug["function_calling"] = "触发文件导入"
        llm_answer = generate_response(
            user_message=payload.message,
            intent=intent,
            context_snapshot=f"{context_snapshot}\n对话历史：{recent_history}",
        )
        if llm_answer:
            follow_up = _follow_up_message(intent, sentiment)
            llm_answer += f"\n\n{follow_up}"
            return llm_answer, intent, sources, debug

        answer = "请在下方点击按钮选择文件上传，支持 JSON 和 CSV 格式的会话数据导入。"
        return answer, intent, sources, debug

    # ── CHAT / DEFAULT ─────────────────────────────────
    llm_answer = generate_response(
        user_message=payload.message,
        intent=intent,
        context_snapshot=f"{context_snapshot}\n对话历史：{recent_history}\n{tone_instruction}",
    )
    if llm_answer:
        follow_up = _follow_up_message(intent, sentiment)
        llm_answer += f"\n\n{follow_up}"
        session_state.recent_messages.append(f"assistant: {llm_answer[:100]}")
        return llm_answer, intent, sources, debug

    return (
        "你好，我可以帮你查询订单、物流和退换货政策。请直接告诉我你的问题。",
        intent, sources, debug,
    )
