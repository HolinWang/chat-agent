from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: str | None = None
    user_id: str | None = None


class ChatResponse(BaseModel):
    answer: str
    intent: str
    sources: list[str] = Field(default_factory=list)
    debug: dict[str, str | list[str]] = Field(default_factory=dict)
