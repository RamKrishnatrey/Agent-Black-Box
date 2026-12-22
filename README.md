# Agent Black Box

**A self-hosted observability companion for AI models and agents.**

Agent Black Box combines a local dashboard, Python SDK, provider adapters, and a planned local model gateway. It records explicitly surfaced telemetry so developers can inspect model calls, tool/skill/MCP executions, latency, token usage, errors, and agent traces.

It does not secretly inspect consumer AI applications or expose hidden model reasoning.

## Current capabilities

- Local FastAPI + SQLite backend and React dashboard.
- Python SDK for recording traces and incremental live snapshots.
- OpenAI Chat Completions, Anthropic Messages, and Google Gemini provider adapters.
- Explicit sync/async capability instrumentation for skills, MCP tools, connectors, and custom tools.
- Privacy-first payload handling: prompt/response and capability payloads are excluded by default.

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r backend/requirements.txt
py -m pip install -r requirements-dev.txt
py -m uvicorn app.main:app --app-dir backend --reload
```

In another terminal, run the frontend with `cd frontend; npm install; npm run dev`.

## Demos

```powershell
py examples/live_trace.py
py examples/capability_instrumentation.py
```

## Optional provider SDKs

```powershell
py -m pip install openai
py -m pip install anthropic
py -m pip install google-genai
```

See [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md) for integration examples and privacy boundaries.

## Tests

```powershell
py -m pytest
```

## Roadmap

- [x] OpenAI, Anthropic, and Gemini initial API adapters
- [x] Incremental live trace snapshots
- [x] Sync/async capability instrumentation helpers
- [ ] Provider streaming and OpenAI Responses API support
- [ ] Universal local model gateway and provider routing
- [ ] Authentication, retention, and redaction controls before remote deployment

## Security

The current API is for local development and has no production-grade authentication. Keep it bound to localhost; never commit provider keys or send secrets in telemetry.
