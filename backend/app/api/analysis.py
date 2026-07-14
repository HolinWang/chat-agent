from __future__ import annotations

from fastapi import APIRouter, Query, Request
from fastapi.responses import StreamingResponse, Response

from ..core.analysis import stream_analysis, generate_export_data, parse_import_data, stream_import_preview


router = APIRouter(prefix="/api", tags=["analysis"])


@router.get("/analysis/stream")
def stream_analysis_endpoint():
    def event_stream():
        for event_json in stream_analysis():
            yield f"data: {event_json}\n\n"
    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/export/conversations")
def export_conversations(
    format: str = Query("json", pattern="^(json|csv)$"),
    include_analysis: bool = Query(False),
):
    data = generate_export_data(format=format, include_analysis=include_analysis)
    media_type = "application/json" if format == "json" else "text/csv"
    filename = f"conversations.{format}"
    return Response(
        content=data,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/import/conversations")
async def import_conversations(request: Request):
    body = await request.body()
    content = body.decode("utf-8")
    format = request.query_params.get("format", "json")
    parsed = parse_import_data(content, format=format)

    def event_stream():
        for event_json in stream_import_preview(parsed):
            yield f"data: {event_json}\n\n"
    return StreamingResponse(event_stream(), media_type="text/event-stream")
