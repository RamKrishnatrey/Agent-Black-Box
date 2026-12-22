from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from blackbox import BlackBoxClient, TraceRecorder
from blackbox.integrations import OpenAIInstrumentor


class FakeOpenAI:
    def __init__(self):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15),
            choices=[SimpleNamespace(
                finish_reason="stop",
                message=SimpleNamespace(content="A short answer"),
            )],
        )


def test_openai_instrumentor_records_metadata_without_content(monkeypatch):
    sent = {}
    monkeypatch.setattr(
        "blackbox.client.urlopen",
        lambda request, timeout: _FakeResponse(sent, request),
    )
    provider = FakeOpenAI()
    trace = TraceRecorder("test openai")
    instrumentor = OpenAIInstrumentor(provider, trace, BlackBoxClient())

    result = instrumentor.chat_completions_create(
        model="gpt-test",
        messages=[{"role": "user", "content": "private prompt"}],
    )
    instrumentor.send()

    assert result.choices[0].message.content == "A short answer"
    event = trace.events[1].to_dict()
    assert event["provider"] == "openai"
    assert event["model"] == "gpt-test"
    assert event["capability_type"] == "model"
    assert event["input"]["message_count"] == 1
    assert "messages" not in event["input"]
    assert event["output"]["usage"]["total_tokens"] == 15
    assert "A short answer" not in str(sent)


class _FakeResponse:
    def __init__(self, sent, request):
        import json
        sent["payload"] = json.loads(request.data.decode("utf-8"))

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return b'{"status":"stored","trace_id":"test"}'
