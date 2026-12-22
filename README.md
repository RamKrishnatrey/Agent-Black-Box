# Agent Black Box

**A flight recorder and observability platform for AI agents.**

Agent Black Box records explicitly surfaced application events—agent runs, tool calls, inputs and outputs, errors, durations, and metadata—so developers can inspect what happened during an execution.

It does **not** inspect or expose hidden model reasoning or private chain-of-thought. It records only events your application deliberately sends to it.

## Current features

- Python SDK for creating traces and recording events.
- `TraceRecorder.capture()` wraps a callable and records its input, output, exceptions, and execution duration.
- FastAPI backend for trace ingestion and retrieval.
- SQLite persistence for locally stored traces.
- HTTP client that sends SDK traces to the backend.
- Dark dashboard for trace exploration and event payload inspection.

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

## Send a successful demo trace

Open a **second** PowerShell terminal:

```powershell
cd C:\Users\Manish\Agent-Black-Box
.\.venv\Scripts\Activate.ps1
git pull origin main
py examples/send_trace.py
```

This runs a local demonstration function, measures its execution time, records input/output, and sends the trace to the API. It is a local demo function, not a live external search integration. Each run generates a fresh trace ID.

## Send a controlled failure trace

```powershell
py examples/send_failure_trace.py
```

This deliberately raises a local `TimeoutError`, records the error and duration, marks the trace as failed, and sends it to the API. In the dashboard, choose **Failures** to inspect it.

## Run tests

```powershell
py -m pytest
```

## Project structure

- `sdk/blackbox/`: Python tracing SDK and HTTP client.
- `backend/app/`: FastAPI application and SQLite persistence.
- `frontend/`: dark React dashboard.
- `examples/`: runnable demonstrations.
- `tests/`: SDK tests.

## Safety and data handling

Use only non-sensitive demo data with the local development server. The current API is intended for local development and does not provide authentication or production-grade access controls. Do not expose it publicly or send secrets, credentials, or personal data.
