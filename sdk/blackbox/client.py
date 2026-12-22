"""HTTP client for sending observable traces to Agent Black Box."""
from __future__ import annotations
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

class BlackBoxClient:
    """Send completed traces or incremental snapshots to a local Black Box API."""
    def __init__(self, base_url: str = "http://127.0.0.1:8000", *, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _send(self, url: str, method: str, trace: Any) -> dict[str, Any]:
        payload = trace.to_dict() if hasattr(trace, "to_dict") else trace
        if not isinstance(payload, dict):
            raise TypeError("trace must be a TraceRecorder or dictionary")
        request = Request(url, data=json.dumps(payload).encode("utf-8"),
                          headers={"Content-Type": "application/json", "Accept": "application/json"},
                          method=method)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Agent Black Box API returned HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise ConnectionError(
                f"Could not reach Agent Black Box API at {self.base_url}. "
                "Make sure the backend is running."
            ) from exc

    def send_trace(self, trace: Any) -> dict[str, Any]:
        """POST a completed trace. Trace IDs must be new."""
        return self._send(f"{self.base_url}/api/v1/traces", "POST", trace)

    def send_snapshot(self, trace: Any) -> dict[str, Any]:
        """PUT the latest full snapshot; call repeatedly while a trace is running."""
        payload = trace.to_dict() if hasattr(trace, "to_dict") else trace
        if not isinstance(payload, dict) or not payload.get("trace_id"):
            raise TypeError("trace must include a trace_id")
        return self._send(
            f"{self.base_url}/api/v1/traces/{payload['trace_id']}/snapshot",
            "PUT", payload,
        )
