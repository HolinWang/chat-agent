import time

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..agents.customer_service import handle_customer_service
from ..core.ag_ui import sse_event, text_chunks, tool_name_for_intent, analysis_data_chunks
from ..core.harness import process_request
from ..schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    result = process_request(payload, handle_customer_service)
    return ChatResponse(
        answer=result.answer,
        intent=result.intent,
        sources=result.sources,
        debug=result.debug,
    )


@router.post("/ag-ui")
def ag_ui_chat(payload: ChatRequest) -> StreamingResponse:
    def event_stream():
        yield sse_event({"type": "RUN_STARTED", "threadId": payload.session_id})
        yield sse_event(
            {
                "type": "STATE_SNAPSHOT",
                "snapshot": {
                    "userId": payload.user_id,
                    "sessionId": payload.session_id,
                    "status": "routing",
                },
            }
        )

        # Immediately tell frontend we're working — sent BEFORE the blocking call
        yield sse_event({"type": "STATE_SNAPSHOT", "snapshot": {"status": "processing", "phase": "thinking"}})

        result = process_request(payload, handle_customer_service)
        tool_name = tool_name_for_intent(result.intent)

        yield sse_event(
            {
                "type": "STEP_STARTED",
                "step": {"id": "intent", "name": f"识别意图：{result.intent}"},
            }
        )
        yield sse_event({"type": "STEP_FINISHED", "step": {"id": "intent"}})

        if tool_name:
            yield sse_event(
                {
                    "type": "STEP_STARTED",
                    "step": {"id": "tool_call", "name": f"调用工具：{tool_name}"},
                }
            )
            yield sse_event(
                {
                    "type": "TOOL_CALL_START",
                    "toolCallId": tool_name,
                    "toolCallName": tool_name,
                }
            )
            yield sse_event(
                {
                    "type": "TOOL_CALL_ARGS",
                    "toolCallId": tool_name,
                    "args": {"message": payload.message, "sources": result.sources},
                }
            )
            yield sse_event({"type": "TOOL_CALL_END", "toolCallId": tool_name})
            yield sse_event({"type": "STEP_FINISHED", "step": {"id": "tool_call"}})
            yield sse_event(
                {
                    "type": "STATE_SNAPSHOT",
                    "snapshot": {
                        "status": "tool_call",
                        "intent": result.intent,
                        "sources": result.sources,
                    },
                }
            )

        yield sse_event(
            {
                "type": "STEP_STARTED",
                "step": {"id": "response", "name": "生成回答"},
            }
        )
        yield sse_event(
            {
                "type": "TEXT_MESSAGE_START",
                "messageId": "assistant-message",
                "role": "assistant",
            }
        )

        # Progressive analysis: interleave ANALYSIS_DATA with text streaming
        if result.analysis_data:
            chunks = analysis_data_chunks(result.analysis_data)
            answer_words = result.answer.split("\n")
            answer_index = 0
            chars_written = 0

            for i, chunk in enumerate(chunks):
                # Stream a portion of the text answer before each analysis chunk
                text_to_stream = "\n".join(answer_words[answer_index:answer_index + 1])
                if text_to_stream:
                    for c in text_chunks(text_to_stream):
                        yield sse_event(
                            {
                                "type": "TEXT_MESSAGE_CONTENT",
                                "messageId": "assistant-message",
                                "delta": c,
                            }
                        )
                        chars_written += len(c)
                        time.sleep(0.02)
                    answer_index += 1

                # Yield progressive analysis chunk
                phase_label = chunk.get("phase", "")
                yield sse_event(
                    {
                        "type": "STATE_SNAPSHOT",
                        "snapshot": {"status": "analyzing", "phase": phase_label},
                    }
                )
                yield sse_event(
                    {
                        "type": "ANALYSIS_DATA",
                        "data": chunk,
                    }
                )
                time.sleep(0.2)

            # Stream remaining answer text
            remaining = "\n".join(answer_words[answer_index:])
            if remaining:
                for c in text_chunks(remaining):
                    yield sse_event(
                        {
                            "type": "TEXT_MESSAGE_CONTENT",
                            "messageId": "assistant-message",
                            "delta": c,
                        }
                    )
                    time.sleep(0.02)
        else:
            # Non-analysis: normal text streaming
            for chunk in text_chunks(result.answer):
                yield sse_event(
                    {
                        "type": "TEXT_MESSAGE_CONTENT",
                        "messageId": "assistant-message",
                        "delta": chunk,
                    }
                )
                time.sleep(0.03)

        yield sse_event(
            {
                "type": "TEXT_MESSAGE_END",
                "messageId": "assistant-message",
                "message": {
                    "role": "assistant",
                    "content": result.answer,
                    "intent": result.intent,
                    "sources": result.sources,
                    "debug": result.debug,
                    "analysisData": result.analysis_data,
                    "actions": result.actions,
                },
            }
        )
        yield sse_event({"type": "STEP_FINISHED", "step": {"id": "response"}})
        yield sse_event(
            {
                "type": "STATE_SNAPSHOT",
                "snapshot": {
                    "status": "done",
                    "intent": result.intent,
                    "sources": result.sources,
                },
            }
        )
        yield sse_event({"type": "RUN_FINISHED", "threadId": payload.session_id})

    return StreamingResponse(event_stream(), media_type="text/event-stream")
