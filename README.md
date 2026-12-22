# Agent Black Box

**A self-hosted observability companion for AI models and agents.**

Agent Black Box is being built as both:
1. A local application with a dashboard that individuals can run on their own devices.
2. A developer SDK and integration layer that people add to their own agents and AI workflows.

It records explicitly surfaced application telemetry—runs, model/provider metadata, tool calls, inputs and outputs (when enabled), errors, durations, token usage, and estimated costs—so users can inspect and compare how their AI systems perform.

It does **not** secretly inspect conversations, read arbitrary AI applications, or expose hidden model reasoning/private chain-of-thought. An integration must deliberately send telemetry to Black Box.

## Product pillars

- **Observer:** inspect agent runs, model calls, tool calls, timelines, errors, and performance.
- **Analyzer:** understand latency, reliability, token usage, and estimated costs.
- **Comparator:** compare two models, agents, or versions on equivalent tasks using recorded measurements and user-defined evaluations.
- **Integration visibility:** show which tools, skills, MCP servers, and connectors an instrumented agent invokes, how often, how long they take, and whether they fail.

## Current implementation

- Python SDK for creating traces and recording events.
- SDK event metadata for capability type, provider, and model identity.
- FastAPI backend for trace ingestion and retrieval.
- SQLite persistence for locally stored traces.
- HTTP client for sending SDK traces to the backend.
- React dashboard for trace exploration, event payloads, execution health, and tool latency analytics.
- Demo scripts for successful, failing, and capability-tagged traces.

An optional OpenAI Chat Completions instrumentor is now available. It records provider/model identity, latency, finish reasons, and token usage. Claude and Gemini adapters, richer capability analytics, a polished installer, and broader integrations remain planned.

## How the product is intended to work

```text
GPT / Claude / Gemini / custom agents
                 |
       SDKs and explicit integrations
                 |
          Black Box API
                 |
       Local storage and analytics
                 |
       Local observability dashboard
```

Users choose which integrations to enable and what telemetry to share. The default direction is local-first/self-hosted.

## Run locally (Windows PowerShell)

From the repository root:

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
py -m pip install -r backend/requirements.txt
py -m pip install -r requirements-dev.txt
py -m uvicorn app.main:app --app-dir backend --reload
```

Keep the backend terminal running. Open http://127.0.0.1:8000/docs to inspect the API.

Start the frontend in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (usually http://localhost:5173).

## Send demo traces

In another terminal from the repository root:

```powershell
.\\.venv\\Scripts\\Activate.ps1
py examples/send_trace.py
py examples/send_failure_trace.py
py examples/send_capability_trace.py
```

The capability example demonstrates explicit skill, MCP tool, connector, and model metadata using local stand-ins. It does not call GPT, Claude, Gemini, or external MCP servers.

## Instrument an OpenAI call

Install the optional provider SDK and set your key in the current PowerShell session:

```powershell
py -m pip install openai
$env:OPENAI_API_KEY = "your-key"
py examples/openai_chat_completion.py
```

Keep the Black Box backend running before executing the example. The OpenAI key is used only by the OpenAI client and is not sent to Black Box. Prompt and response text are excluded by default; the trace stores model identity, request size, latency, finish reason, and token usage. See [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md) for the integration model and limitations.

## Run tests

```powershell
py -m pytest
```

## Project structure

- `sdk/blackbox/`: Python tracing SDK and HTTP client.
- `backend/app/`: FastAPI application, persistence, and analytics.
- `frontend/`: React dashboard.
- `examples/`: runnable demonstrations.
- `tests/`: SDK and analytics tests.
- `docs/`: product and technical plans.

## Privacy and security

The current API is intended for local development and does not provide production-grade authentication or access controls. Do not expose it publicly or send secrets, credentials, or sensitive personal data. Before broader distribution, the project needs authentication, redaction controls, retention settings, secure defaults, and documented threat boundaries.
