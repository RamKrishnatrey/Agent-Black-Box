"""Versioned trace ingestion, retrieval, analytics, and gateway routes."""
from fastapi import APIRouter, HTTPException, Query, status
from app.core.database import get_trace, list_traces, save_trace, upsert_trace_snapshot
from app.models.trace import TraceIn, TraceSummary
from app.models.gateway import GatewayChatRequest
from app.services.analytics import summarize_traces
from app.services.gateway import GatewayError, chat_completion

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

@router.put("/traces/{trace_id}/snapshot")
def ingest_trace_snapshot(trace_id: str, trace: TraceIn) -> dict[str, str | int]:
    if trace_id != trace.trace_id:
        raise HTTPException(status_code=400, detail="Path trace_id must match payload trace_id.")
    upsert_trace_snapshot(trace.model_dump(mode="json"))
    return {"status": "snapshot_updated", "trace_id": trace_id, "event_count": len(trace.events)}

@router.post("/gateway/chat/completions")
def gateway_chat(request: GatewayChatRequest) -> dict:
    """Forward an OpenAI-compatible request through the local gateway."""
    try:
        return chat_completion(provider=request.provider, model=request.model,
            messages=[message.model_dump() for message in request.messages],
            base_url=request.base_url, temperature=request.temperature,
            max_tokens=request.max_tokens)
    except GatewayError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

@router.get("/traces", response_model=list[TraceSummary])
def read_traces(limit: int = Query(default=50, ge=1, le=200)) -> list[dict]:
    return list_traces(limit)

@router.get("/traces/{trace_id}")
def read_trace(trace_id: str) -> dict:
    trace = get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found.")
    return trace

@router.get("/analytics/summary")
def read_analytics_summary(limit: int = Query(default=200, ge=1, le=200)) -> dict:
    summaries = list_traces(limit)
    traces = [trace for summary in summaries
              if (trace := get_trace(summary["trace_id"])) is not None]
    return summarize_traces(traces)
