from __future__ import annotations
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))
from blackbox import BlackBoxClient, TraceRecorder
from blackbox.integrations import AnthropicInstrumentor, GeminiInstrumentor

def test_anthropic_records_usage_without_message_content():
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **kw: SimpleNamespace(
        usage=SimpleNamespace(input_tokens=12, output_tokens=7),
        content=[SimpleNamespace(type="text", text="private answer")], stop_reason="end_turn")))
    trace = TraceRecorder("claude test")
    adapter = AnthropicInstrumentor(client, trace, BlackBoxClient())
    result = adapter.messages_create(model="claude-test", max_tokens=100,
        messages=[{"role":"user","content":"private prompt"}])
    event = trace.events[-1].to_dict()
    assert result.stop_reason == "end_turn"
    assert event["provider"] == "anthropic"
    assert event["output"]["usage"]["input_tokens"] == 12
    assert "private answer" not in str(event)
    assert "messages" not in str(event["input"])

def test_gemini_records_usage_without_prompt_content():
    client = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw: SimpleNamespace(
        usage_metadata=SimpleNamespace(prompt_token_count=9, candidates_token_count=4,
                                       total_token_count=13),
        candidates=[SimpleNamespace(finish_reason="STOP")], text="private answer")))
    trace = TraceRecorder("gemini test")
    adapter = GeminiInstrumentor(client, trace, BlackBoxClient())
    result = adapter.generate_content(model="gemini-test", contents="private prompt")
    event = trace.events[-1].to_dict()
    assert result.text == "private answer"
    assert event["provider"] == "google"
    assert event["output"]["usage"]["total_tokens"] == 13
    assert "private answer" not in str(event)
    assert "private prompt" not in str(event)
