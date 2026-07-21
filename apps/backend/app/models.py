from typing import Any, Literal

from pydantic import BaseModel


class Filters(BaseModel):
    department: str | None = None
    task_category: str | None = None
    app_used: str | None = None
    employee_id: str | None = None
    week: int | None = None

    def as_dict(self) -> dict:
        return {k: v for k, v in self.model_dump().items() if v is not None}


AggregateType = Literal["headline", "breakdown", "ranking", "employeeProfile", "wowTrend", "anomaly"]


class AggregateRequest(BaseModel):
    type: AggregateType
    filters: Filters = Filters()
    params: dict[str, Any] = {}


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]


class ToolCallRecord(BaseModel):
    name: str
    args: dict[str, Any]
    result: Any


class ChatResponse(BaseModel):
    reply: str
    tool_calls: list[ToolCallRecord]