from __future__ import annotations

from pydantic import BaseModel, Field


class IntentDistribution(BaseModel):
    intent: str
    count: int
    percentage: float


class TimelinePoint(BaseModel):
    date: str
    count: int


class TopPolicy(BaseModel):
    topic: str
    hits: int


class AnalysisResult(BaseModel):
    total_conversations: int = 0
    total_messages: int = 0
    intent_distribution: list[IntentDistribution] = Field(default_factory=list)
    timeline: list[TimelinePoint] = Field(default_factory=list)
    top_policies: list[TopPolicy] = Field(default_factory=list)
    avg_response_time: str = "0s"
    popular_order_ids: list[str] = Field(default_factory=list)


class ExportRequest(BaseModel):
    format: str = "json"
    include_analysis: bool = False
