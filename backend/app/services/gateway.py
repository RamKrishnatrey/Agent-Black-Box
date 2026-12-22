"""Local OpenAI-compatible gateway with privacy-conscious request telemetry."""
from __future__ import annotations
import json
import os
from time import perf_counter
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4
from app.core.database import save_trace

PROVIDERS = {
    "openai": ("https://api.openai.com/v1", "OPENAI_API_KEY"),
    "ollama": ("http://127.0.0.1:11434/v1", None),
    "custom": (None, "BLACKBOX_GATEWAY_API_KEY"),
}

class GatewayError(RuntimeError):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code

def resolve_provider(provider: str, base_url: str | None) -> tuple[str, str | None]:
    if provider not in PROVIDERS:
        raise GatewayError(400, "Unsupported provider. Choose openai, ollama, or custom.")
    default_url, key_env = PROVIDERS[provider]
    resolved_url = (base_url or os.getenv("BLACKBOX_GATEWAY_BASE_URL") if provider == "custom"
                    else base_url or default_url)
    if not resolved_url:
        raise GatewayError(400, "custom provider requires base_url or BLACKBOX_GATEWAY_BASE_URL.")
    api_key = os.getenv(key_env) if key_env else None
    if provider in {"openai", "custom"} and not api_key:
        raise GatewayError(503, f"Missing provider credential: set {key_env} in the backend environment.")
    return resolved_url.rstrip("/"), api_key

def chat_completion(*, provider: str, model: str, messages: list[dict[str, Any]],
                    base_url: str | None = None, temperature: float | None = None,
                    max_tokens: int | None = None, timeout: float = 90.0) -> dict[str, Any]:
    """Forward a non-streaming OpenAI-compatible chat request and persist metadata only."""
    upstream, api_key = resolve_provider(provider, base_url)
    body: dict[str, Any] = {"model": model, "messages": messages, "stream": False}
    if temperature is not None:
        body["temperature"] = temperature
    if max_tokens is not None:
        body["max_tokens"] = max_tokens
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = Request(f"{upstream}/chat/completions", data=json.dumps(body).encode(),
                      headers=headers, method="POST")
    trace_id = str(uuid4())
    started = perf_counter()
    try:
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1000]
        _store_gateway_trace(trace_id, provider, model, started, "error", None,
                             {"type": "UpstreamHTTPError", "message": f"HTTP {exc.code}: {detail}"})
        raise GatewayError(502, f"Upstream provider returned HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError) as exc:
        _store_gateway_trace(trace_id, provider, model, started, "error", None,
                             {"type": type(exc).__name__, "message": str(exc)})
        raise GatewayError(502, f"Could not reach {provider} upstream: {exc}") from exc
    usage = result.get("usage") if isinstance(result, dict) else None
    _store_gateway_trace(trace_id, provider, model, started, "success", usage, None)
    if isinstance(result, dict):
        result.setdefault("blackbox", {"trace_id": trace_id, "provider": provider})
    return result

def _store_gateway_trace(trace_id: str, provider: str, model: str, started: float,
                         outcome: str, usage: Any, error: dict[str, str] | None) -> None:
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    elapsed = (perf_counter() - started) * 1000
    event = {
        "event_id": str(uuid4()), "trace_id": trace_id,
        "event_type": "gateway.request", "name": "gateway.chat.completions",
        "timestamp": now.isoformat(), "status": "error" if outcome == "error" else "success",
        "input": {"provider": provider, "model": model, "payload_captured": False},
        "output": {"usage": usage} if usage is not None else None,
        "error": error, "duration_ms": elapsed,
        "metadata": {"gateway": True}, "capability_type": "model",
        "provider": provider, "model": model,
    }
    save_trace({"trace_id": trace_id, "name": f"Gateway: {provider}/{model}",
        "started_at": now.isoformat(), "finished_at": now.isoformat(),
        "status": outcome, "events": [event]})
