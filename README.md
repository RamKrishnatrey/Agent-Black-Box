# Agent Black Box

**A flight recorder and observability platform for AI agents.**

Agent Black Box records explicitly surfaced application events—agent runs, tool calls, inputs and outputs, errors, durations, and metadata—so developers can inspect what happened during an execution.

It does **not** inspect or expose hidden model reasoning or private chain-of-thought. It records only events your application deliberately sends to it.

## Current features

- Python SDK for creating traces and recording events.
- FastAPI backend for trace ingestion and retrieval.
- SQLite persistence for locally stored traces.
- HTTP client that sends SDK traces to the backend.

## Run locally (Windows PowerShell)

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r backend/requirements.txt
py -m pip install -r requirements-dev.txt
py -m uvicorn app.main:app --app-dir backend --reload
```

Keep the backend terminal running. Open http://127.0.0.1:8000/docs to inspect the API.

## Send your first SDK trace

Open a **second** PowerShell terminal, activate the same environment, and run:

```powershell
.\.venv\Scripts\Activate.ps1
py examples/send_trace.py
```

The example sends a simulated tool-call trace to the local API. A successful response looks like:

```json
{"status": "stored", "trace_id": "<generated-trace-id>"}
```

Then use `GET /api/v1/traces` in the API docs to retrieve it. Each run generates a fresh trace ID, so rerunning the example does not collide with an earlier trace.

## Run tests

```powershell
py -m pytest
```

## Project structure

- `sdk/blackbox/`: Python tracing SDK and HTTP client.
- `backend/app/`: FastAPI application and SQLite persistence.
- `examples/`: runnable demonstrations.
- `tests/`: SDK tests.

## Safety and data handling

Use only non-sensitive demo data with the local development server. The current API is intended for local development and does not provide authentication or production-grade access controls. Do not expose it publicly or send secrets, credentials, or personal data.
