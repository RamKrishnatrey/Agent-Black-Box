"""Validated request and response models for traces."""
from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

CapabilityType = Literal["skill", "mcp_tool", "connector", "tool", "model"]

class TraceEventIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: str
    trace_id: str
    event_type: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=200)
    timestamp: datetime
    status: Literal["started", "success", "error"]
    input: Any = None
    output: Any = None
    error: dict[str, str] | None = None
    duration_ms: float | None = Field(default=None, ge=0)
    metadata: dict[str, Any] = Field(default_factory=dict)
    capability_type: CapabilityType | None = None
    provider: str | None = Field(default=None, max_length=100)
    model: str | None = Field(default=None, max_length=150)

class TraceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    trace_id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=200)
    started_at: datetime
    finished_at: datetime | None = None
    status: Literal["running", "success", "error"]
    events: list[TraceEventIn] = Field(default_factory=list, max_length=5000)

class TraceSummary(BaseModel):
    trace_id: str
    name: str
    started_at: datetime
    finished_at: datetime | None
    status: str
    event_count: int
