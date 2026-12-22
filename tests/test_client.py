from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import BlackBoxClient, TraceRecorder


class FakeResponse:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return b'{"status":"stored","trace_id":"test-trace"}'


def test_client_posts_trace_to_api(monkeypatch) -> None:
    captured = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["method"] = request.method
        captured["timeout"] = timeout
        captured["body"] = json.loads(request.data.decode("utf-8"))
        return FakeResponse()

    monkeypatch.setattr("blackbox.client.urlopen", fake_urlopen)
    trace = TraceRecorder("client test", trace_id="test-trace")
    trace.finish()

    result = BlackBoxClient("http://localhost:8000").send_trace(trace)

    assert result == {"status": "stored", "trace_id": "test-trace"}
    assert captured["url"] == "http://localhost:8000/api/v1/traces"
    assert captured["method"] == "POST"
    assert captured["body"]["trace_id"] == "test-trace"
