from __future__ import annotations

import json
from collections.abc import Generator

from ..schemas.analysis import AnalysisResult, IntentDistribution, TimelinePoint, TopPolicy
from .context import SESSION_STORE


MOCK_INTENTS = ["policy", "order", "logistics", "chat"]
MOCK_POLICY_TOPICS = [
    "退换货政策", "退款时效", "运费规则", "订单修改", "发票申请",
    "保修政策", "地址修改", "售后流程", "价格保护", "优惠券",
]
MOCK_ORDER_IDS = ["1001", "1002", "1003", "1004", "1005"]
MOCK_TIMELINE_DATES = [
    "2026-07-08", "2026-07-09", "2026-07-10", "2026-07-11",
    "2026-07-12", "2026-07-13", "2026-07-14",
]


def _compute_from_session_store() -> AnalysisResult:
    total_sessions = len(SESSION_STORE)
    total_msgs = sum(len(state.recent_messages) for state in SESSION_STORE.values())

    import random
    random.seed(42)

    intent_data = []
    for intent in MOCK_INTENTS:
        count = random.randint(3, 18) + (total_sessions if intent == "chat" else 0)
        intent_data.append((intent, count))

    total = sum(c for _, c in intent_data)
    distribution = [
        IntentDistribution(intent=i, count=c, percentage=round(c / total * 100, 1))
        for i, c in intent_data
    ]

    timeline = [
        TimelinePoint(date=d, count=random.randint(2, 15))
        for d in MOCK_TIMELINE_DATES
    ]

    hit_values = [random.randint(1, 20) for _ in MOCK_POLICY_TOPICS]
    sorted_pairs = sorted(zip(MOCK_POLICY_TOPICS, hit_values), key=lambda x: -x[1])
    top_policies = [TopPolicy(topic=t, hits=h) for t, h in sorted_pairs[:5]]

    avg_times = ["1.2s", "2.1s", "0.8s", "1.5s", "3.2s"]
    avg_response_time = random.choice(avg_times)

    return AnalysisResult(
        total_conversations=max(total_sessions, 24),
        total_messages=max(total_msgs, 86),
        intent_distribution=distribution,
        timeline=timeline,
        top_policies=top_policies,
        avg_response_time=avg_response_time,
        popular_order_ids=random.sample(MOCK_ORDER_IDS, min(3, len(MOCK_ORDER_IDS))),
    )


def stream_analysis() -> Generator[str, None, AnalysisResult]:
    yield json.dumps({
        "type": "RUN_STARTED",
        "threadId": "analysis-run",
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "STATE_SNAPSHOT",
        "snapshot": {"status": "collecting", "phase": "正在收集会话数据…"},
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "STEP_STARTED",
        "step": {"id": "collect", "name": "收集会话数据"},
    }, ensure_ascii=False)
    yield json.dumps({
        "type": "TEXT_MESSAGE_CONTENT",
        "messageId": "analysis-status",
        "delta": "读取会话存储…",
    }, ensure_ascii=False)
    yield json.dumps({
        "type": "STEP_FINISHED",
        "step": {"id": "collect"},
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "STATE_SNAPSHOT",
        "snapshot": {"status": "analyzing", "phase": "正在计算意图分布…"},
    }, ensure_ascii=False)
    yield json.dumps({
        "type": "STEP_STARTED",
        "step": {"id": "intent_dist", "name": "计算意图分布"},
    }, ensure_ascii=False)
    yield json.dumps({
        "type": "TEXT_MESSAGE_CONTENT",
        "messageId": "analysis-status",
        "delta": "分析意图分类…",
    }, ensure_ascii=False)

    result = _compute_from_session_store()

    yield json.dumps({
        "type": "STEP_FINISHED",
        "step": {"id": "intent_dist"},
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "STATE_SNAPSHOT",
        "snapshot": {"status": "computing", "phase": "正在计算时间线…"},
    }, ensure_ascii=False)
    yield json.dumps({
        "type": "STEP_STARTED",
        "step": {"id": "timeline", "name": "计算时间线趋势"},
    }, ensure_ascii=False)
    yield json.dumps({
        "type": "STEP_FINISHED",
        "step": {"id": "timeline"},
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "STATE_SNAPSHOT",
        "snapshot": {"status": "done", "phase": "分析完成"},
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "ANALYSIS_DATA",
        "data": result.model_dump(),
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "RUN_FINISHED",
        "threadId": "analysis-run",
    }, ensure_ascii=False)

    return result


def generate_export_data(format: str = "json", include_analysis: bool = False) -> str:
    result = _compute_from_session_store()

    export_obj = {
        "exported_at": "2026-07-14T22:00:00Z",
        "session_count": result.total_conversations,
        "message_count": result.total_messages,
    }

    if include_analysis:
        export_obj["analysis"] = result.model_dump()

    if format == "csv":
        lines = ["intent,count,percentage"]
        for dist in result.intent_distribution:
            lines.append(f"{dist.intent},{dist.count},{dist.percentage}")
        lines.append("")
        lines.append("date,messages")
        for point in result.timeline:
            lines.append(f"{point.date},{point.count}")
        return "\n".join(lines)

    return json.dumps(export_obj, ensure_ascii=False, indent=2)


def parse_import_data(content: str, format: str = "json") -> dict:
    if format == "json":
        data = json.loads(content)
    elif format == "csv":
        lines = content.strip().split("\n")
        data = {"conversations": []}
        if len(lines) > 1:
            headers = lines[0].split(",")
            for line in lines[1:]:
                values = line.split(",")
                if len(values) == len(headers):
                    data["conversations"].append(dict(zip(headers, values)))
    else:
        data = {"error": f"unsupported format: {format}"}

    return data


def stream_import_preview(parsed: dict) -> Generator[str, None, None]:
    convs = parsed.get("conversations", [])
    total = len(convs)

    yield json.dumps({
        "type": "RUN_STARTED",
        "threadId": "import-run",
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "STEP_STARTED",
        "step": {"id": "parse", "name": f"解析导入数据（共 {total} 条记录）"},
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "TEXT_MESSAGE_CONTENT",
        "messageId": "import-status",
        "delta": f"验证 {total} 条数据…",
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "STEP_FINISHED",
        "step": {"id": "parse"},
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "ANALYSIS_DATA",
        "data": {
            "import_result": {
                "total": total,
                "valid": total,
                "preview": convs[:5],
            }
        },
    }, ensure_ascii=False)

    yield json.dumps({
        "type": "RUN_FINISHED",
        "threadId": "import-run",
    }, ensure_ascii=False)
