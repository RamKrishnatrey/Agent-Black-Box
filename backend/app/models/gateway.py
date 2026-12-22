"""Validated local gateway request schema."""
from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

class GatewayMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=200000)

class GatewayChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider: Literal["openai", "ollama", "custom"] = "ollama"
    model: str = Field(min_length=1, max_length=150)
    messages: list[GatewayMessage] = Field(min_length=1, max_length=100)
    base_url: str | None = Field(default=None, max_length=500)
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_tokens: int | None = Field(default=None, ge=1, le=32768)
