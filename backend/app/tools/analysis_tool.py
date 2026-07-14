from __future__ import annotations

from ..core.analysis import _compute_from_session_store


def run_analysis() -> dict:
    result = _compute_from_session_store()
    return result.model_dump()


def generate_export_text(format: str = "json") -> str:
    result = _compute_from_session_store()
    fmt = format.lower()
    if fmt == "csv":
        return "CSV 导出包含意图分布统计和时间线趋势数据。"

    dist_lines = []
    for item in result.intent_distribution:
        dist_lines.append(f"  {item.intent}: {item.count} 次 ({item.percentage}%）")

    return (
        f"会话数据概览（JSON 格式）:\n"
        f"• 总会话数：{result.total_conversations}\n"
        f"• 总消息数：{result.total_messages}\n"
        f"• 平均响应时间：{result.avg_response_time}\n"
        f"• 意图分布：\n" + "\n".join(dist_lines)
    )
