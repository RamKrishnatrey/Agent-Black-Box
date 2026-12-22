"""SQLite persistence for local trace storage."""
import json
import os
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "agent_black_box.sqlite3"
DB_PATH = Path(os.getenv("AGENT_BLACK_BOX_DB", str(DEFAULT_DB_PATH)))

def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS traces (
                trace_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                started_at TEXT NOT NULL,
                finished_at TEXT,
                status TEXT NOT NULL,
                payload_json TEXT NOT NULL
            )
        """)

def _trace_values(payload: dict[str, Any]) -> tuple:
    return (payload["trace_id"], payload["name"], payload["started_at"],
            payload.get("finished_at"), payload["status"],
            json.dumps(payload, ensure_ascii=False))

def save_trace(payload: dict[str, Any]) -> None:
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO traces (trace_id, name, started_at, finished_at, status, payload_json)
            VALUES (?, ?, ?, ?, ?, ?)
        """, _trace_values(payload))

def upsert_trace_snapshot(payload: dict[str, Any]) -> None:
    """Insert or replace the latest full snapshot of a running trace."""
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO traces (trace_id, name, started_at, finished_at, status, payload_json)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(trace_id) DO UPDATE SET
                name=excluded.name,
                started_at=excluded.started_at,
                finished_at=excluded.finished_at,
                status=excluded.status,
                payload_json=excluded.payload_json
        """, _trace_values(payload))

def list_traces(limit: int = 50) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT trace_id, name, started_at, finished_at, status, payload_json
            FROM traces ORDER BY started_at DESC LIMIT ?
        """, (limit,)).fetchall()
    return [{
        "trace_id": row["trace_id"], "name": row["name"],
        "started_at": row["started_at"], "finished_at": row["finished_at"],
        "status": row["status"],
        "event_count": len(json.loads(row["payload_json"]).get("events", []))
    } for row in rows]

def get_trace(trace_id: str) -> dict[str, Any] | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT payload_json FROM traces WHERE trace_id = ?", (trace_id,)
        ).fetchone()
    return json.loads(row["payload_json"]) if row else None
