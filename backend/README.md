# Backend API

## Local setup

From the repository root:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload
```

Open http://127.0.0.1:8000/docs for interactive API documentation and http://127.0.0.1:8000/health for the health check.

## Endpoints

- GET /health — service health
- GET /api/v1/ — API status
- POST /api/v1/traces — store a trace payload
- GET /api/v1/traces — list recent traces
- GET /api/v1/traces/{trace_id} — fetch one trace with its events

SQLite is created automatically on first startup. Set AGENT_BLACK_BOX_DB to use a different database path.

This first backend milestone stores explicitly captured events. It does not inspect model internals or execute recorded tool calls.
