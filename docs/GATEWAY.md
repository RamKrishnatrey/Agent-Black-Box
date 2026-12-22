# Local model gateway (initial milestone)

The gateway exposes a single non-streaming OpenAI-compatible chat endpoint:

`POST http://127.0.0.1:8000/api/v1/gateway/chat/completions`

Supported providers in this initial milestone:
- `ollama`: forwards to `http://127.0.0.1:11434/v1` by default; no provider key required.
- `openai`: forwards to OpenAI and reads `OPENAI_API_KEY` from the backend process environment.
- `custom`: forwards to a caller-supplied OpenAI-compatible `base_url` and reads `BLACKBOX_GATEWAY_API_KEY` from the backend process environment.

Example body:

```json
{
  "provider": "ollama",
  "model": "llama3.2",
  "messages": [{"role": "user", "content": "Hello"}]
}
```

The gateway returns the upstream response plus a `blackbox.trace_id` field. It stores provider, model, latency, outcome, and returned usage metadata. It does not store request messages or response content. Provider keys are read from environment variables and are never added to trace data.

OpenAI setup in PowerShell (set this in the same terminal used to start the backend):

```powershell
$env:OPENAI_API_KEY = "your-provider-api-key"
py -m uvicorn app.main:app --app-dir backend --reload
```

Ollama must be running locally and have the requested model available. For example, `ollama pull llama3.2`.

This is an early local-development gateway: non-streaming only, synchronous forwarding, localhost deployment assumed, no authentication, rate limiting, provider retry policy, or production hardening. Do not expose it to the public internet. Claude and Gemini are currently supported through their SDK instrumentors; native gateway routing for those providers is a later milestone.
