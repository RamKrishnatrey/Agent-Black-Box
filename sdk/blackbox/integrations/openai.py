"""Instrumentation for the official OpenAI Python client.

The API key stays inside the OpenAI client. This module never reads, stores, or
sends credentials to Agent Black Box. Request/response content is omitted by
default; enable capture_content only when the user explicitly wants it stored.
"""
from __future__ import annotations

from time import perf_counter
from typing import Any

from ..client import BlackBoxClient
from ..tracer import TraceRecorder


class OpenAIInstrumentor:
    """Record Chat Completions calls made through an existing OpenAI client."""

    def __init__(
        self,
        client: Any,
        trace: TraceRecorder,
        blackbox: BlackBoxClient,
        *,
        capture_content: bool = False,
    ) -> None:
        self.client = client
        self.trace = trace
        self.blackbox = blackbox
        self.capture_content = capture_content

    def chat_completions_create(self, **kwargs: Any) -> Any:
        """Call client.chat.completions.create once and record its outcome."""
        model = str(kwargs.get("model") or "unknown")
        safe_input: dict[str, Any] = {
            "model": model,
            "message_count": len(kwargs.get("messages") or []),
            "stream": bool(kwargs.get("stream", False)),
        }
        if self.capture_content:
            safe_input["messages"] = kwargs.get("messages")

        started = perf_counter()
        try:
            response = self.client.chat.completions.create(**kwargs)
        except Exception as exc:
            self.trace.record(
                "model.request",
                name="openai.chat.completions",
                status="error",
                input=safe_input,
                error={"type": type(exc).__name__, "message": str(exc)},
                duration_ms=(perf_counter() - started) * 1000,
                capability_type="model",
                provider="openai",
                model=model,
            )
            raise

        usage = getattr(response, "usage", None)
        usage_data = None
        if usage is not None:
            usage_data = {
                "prompt_tokens": getattr(usage, "prompt_tokens", None),
                "completion_tokens": getattr(usage, "completion_tokens", None),
                "total_tokens": getattr(usage, "total_tokens", None),
            }

        choices = getattr(response, "choices", []) or []
        finish_reasons = [
            getattr(choice, "finish_reason", None) for choice in choices
        ]
        safe_output: dict[str, Any] = {
            "usage": usage_data,
            "finish_reasons": finish_reasons,
            "choice_count": len(choices),
        }
        if self.capture_content and choices:
            safe_output["choices"] = [
                {
                    "content": getattr(getattr(choice, "message", None), "content", None),
                    "finish_reason": getattr(choice, "finish_reason", None),
                }
                for choice in choices
            ]

        self.trace.record(
            "model.response",
            name="openai.chat.completions",
            status="success",
            input=safe_input,
            output=safe_output,
            duration_ms=(perf_counter() - started) * 1000,
            metadata={"usage": usage_data} if usage_data else {},
            capability_type="model",
            provider="openai",
            model=model,
        )
        return response

    def send(self) -> dict[str, Any]:
        """Finish the trace and send it to the configured local Black Box API."""
        if self.trace.status == "running":
            self.trace.finish()
        return self.blackbox.send_trace(self.trace)
