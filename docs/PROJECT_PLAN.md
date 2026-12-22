# Project Plan

## Product goal

Build a flight recorder and observability platform for AI agents. Capture explicitly surfaced application events so developers can inspect execution timelines, tool calls, inputs/outputs, failures, retries, durations, and optional token/cost metadata.

The product records application-provided events only. It does not reveal hidden model reasoning or private chain-of-thought.

## Current foundation

- Python SDK: TraceRecorder and TraceEvent.
- FastAPI ingestion and retrieval API.
- SQLite persistence.
- SDK HTTP client for submitting completed traces.
- Runnable local integration example.

## Next milestones

1. Add integration tests against a temporary SQLite database.
2. Build trace detail and event timeline endpoints/UI.
3. Add filtering and failure/cost analytics.
4. Design replay of stored event sequences, clearly distinguishing stored-event playback from re-executing external tools or models.
5. Add authentication, redaction, retention, and deployment controls before any hosted/public use.
