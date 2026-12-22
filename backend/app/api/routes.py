"""Versioned trace ingestion and retrieval routes."""
from fastapi import APIRouter, HTTPException, Query, status
from app.core.database import get_trace, list_traces, save_trace
from app.models.trace import TraceIn, TraceSummary

router = APIRouter(prefix="/api/v1", tags=["traces"])

@router.get("/")
def api_status() -> dict[str, str]:
    return {"status": "ok", "message": "Agent Black Box API v1"}

@router.post("/traces", status_code=status.HTTP_201_CREATED)
def ingest_trace(trace: TraceIn) -> dict[str, str]:
    payload = trace.model_dump(mode="json")
    try:
        save_trace(payload)
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            raise HTTPException(status_code=409, detail="Trace ID already exists.") from exc
        raise
    return {"status": "stored", "trace_id": trace.trace_id}

@router.get("/traces", response_model=list[TraceSummary])
def read_traces(limit: int = Query(default=50, ge=1, le=200)) -> list[dict]:
    return list_traces(limit)

@router.get("/traces/{trace_id}")
def read_trace(trace_id: str) -> dict:
    trace = get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found.")
    return trace
