from __future__ import annotations
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.services import gateway

class FakeResponse:
    def __init__(self, payload): self.payload = payload
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self): return json.dumps(self.payload).encode()

def test_ollama_gateway_forwards_request_and_hides_payload(monkeypatch):
    captured = {}
    stored = {}
    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["body"] = json.loads(request.data.decode())
        return FakeResponse({"id":"chat-1","choices":[{"message":{"role":"assistant","content":"hello"}}],
                             "usage":{"prompt_tokens":4,"completion_tokens":2,"total_tokens":6}})
    monkeypatch.setattr(gateway, "urlopen", fake_urlopen)
    monkeypatch.setattr(gateway, "save_trace", lambda payload: stored.update(payload))
    result = gateway.chat_completion(provider="ollama", model="llama3.2",
        messages=[{"role":"user","content":"secret prompt"}])
    assert captured["url"] == "http://127.0.0.1:11434/v1/chat/completions"
    assert captured["body"]["messages"][0]["content"] == "secret prompt"
    assert "Authorization" not in captured["headers"]
    assert result["blackbox"]["provider"] == "ollama"
    assert stored["events"][0]["input"]["payload_captured"] is False
    assert "secret prompt" not in str(stored)

def test_openai_gateway_uses_environment_key(monkeypatch):
    captured = {}
    monkeypatch.setenv("OPENAI_API_KEY", "local-test-key")
    monkeypatch.setattr(gateway, "save_trace", lambda payload: None)
    def fake_urlopen(request, timeout):
        captured.update(url=request.full_url, headers=dict(request.header_items()))
        return FakeResponse({"choices":[]})
    monkeypatch.setattr(gateway, "urlopen", fake_urlopen)
    gateway.chat_completion(provider="openai", model="gpt-test",
        messages=[{"role":"user","content":"hi"}])
    assert captured["url"] == "https://api.openai.com/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer local-test-key"

def test_custom_gateway_requires_base_url_and_key(monkeypatch):
    monkeypatch.delenv("BLACKBOX_GATEWAY_BASE_URL", raising=False)
    monkeypatch.delenv("BLACKBOX_GATEWAY_API_KEY", raising=False)
    from app.services.gateway import GatewayError
    import pytest
    with pytest.raises(GatewayError):
        gateway.resolve_provider("custom", None)
