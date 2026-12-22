# Provider integrations

## API instrumentation vs. consumer apps

Provider API instrumentation observes calls made by software through an explicitly wrapped provider SDK. An API key does not grant access to unrelated ChatGPT, Claude, or Gemini app sessions, browser history, or private conversations. Consumer-app activity requires an explicit supported integration or telemetry from the host application.

## OpenAI Chat Completions

Install `openai`, create the normal OpenAI client, then pass it to `OpenAIInstrumentor`. The adapter records model identity, duration, usage, finish reasons, and errors. Prompt/response text is excluded unless `capture_content=True`.

## Anthropic Claude Messages API

Install the optional SDK with `py -m pip install anthropic`. Use the existing configured Anthropic client:

```python
from anthropic import Anthropic
from blackbox import BlackBoxClient, TraceRecorder
from blackbox.integrations import AnthropicInstrumentor

trace = TraceRecorder("claude workflow")
instrumentor = AnthropicInstrumentor(Anthropic(), trace, BlackBoxClient())
response = instrumentor.messages_create(
    model="claude-sonnet-4-5", max_tokens=300,
    messages=[{"role": "user", "content": "Hello"}],
)
instrumentor.send()
```

The API key remains with the Anthropic client. By default, the trace stores model, message count, latency, token usage, stop reason, and error metadata—not prompt or response text.

## Google Gemini

Install the optional SDK with `py -m pip install google-genai`:

```python
from google import genai
from blackbox import BlackBoxClient, TraceRecorder
from blackbox.integrations import GeminiInstrumentor

trace = TraceRecorder("gemini workflow")
instrumentor = GeminiInstrumentor(genai.Client(), trace, BlackBoxClient())
response = instrumentor.generate_content(model="gemini-2.5-flash", contents="Hello")
instrumentor.send()
```

The adapter records model, content type/count, latency, token usage, candidate count, finish reason, and errors. Content is excluded by default.

## Skills, MCP tools, connectors, and custom agents

Use `TraceRecorder.record()` or `TraceRecorder.capture()` around the actual skill/tool execution and set `capability_type` to `skill`, `mcp_tool`, `connector`, or `tool`. Black Box only sees executions explicitly reported by the host or integration; it does not discover hidden tools automatically.

## Gateway direction

A future local gateway will observe only requests deliberately routed through it. It will not inspect unrelated consumer-app sessions. Provider credentials should remain local and must never be written into trace payloads. Gateway authentication, request redaction, streaming support, and production hardening are required before exposing it beyond localhost.

## Privacy and security

Payload capture is off by default. Enable it only when appropriate for the data. The local API currently has no production-grade authentication or access controls; do not expose it publicly.
