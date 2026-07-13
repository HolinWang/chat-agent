from fastapi import APIRouter

from ..agents.customer_service import handle_customer_service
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
