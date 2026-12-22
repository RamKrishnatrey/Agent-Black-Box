# Project Plan

## Goal

Build a developer tool that records and explains the observable execution of AI agents. Developers should be able to inspect what ran, which tools were called, what data was captured, where failures occurred, and how long operations took.

## MVP scope

- A trace groups events from one agent run.
- Events include IDs, timestamps, names, status, optional duration, input/output, errors, and metadata.
- A Python SDK records events explicitly emitted by the application.
- A FastAPI service ingests and retrieves traces.
- SQLite supports local development.
- A deterministic sample agent demonstrates the workflow.

## Initial event types

`trace.started`, `step.started`, `tool.called`, `step.completed`, `step.failed`, `trace.completed`, `trace.failed`.

## Milestones

### Foundation
- [ ] Define versioned Pydantic event and trace models.
- [ ] Implement SQLite persistence.
- [ ] Add health, ingestion, and read endpoints.
- [ ] Add Python SDK and sample agent.
- [ ] Add tests.

### Dashboard
- [ ] Trace list and trace detail pages.
- [ ] Chronological event timeline.
- [ ] Event inspector for structured input/output.
- [ ] Clear error and duration presentation.

### Reliability
- [ ] Configurable redaction rules.
- [ ] Filtering and search.
- [ ] Replay stored events without executing tools.
- [ ] Clearly distinguish event replay from a genuine external rerun.

### Analytics
- [ ] Duration and failure summaries.
- [ ] Token/cost metadata when supplied.
- [ ] Optional framework integrations.

## Safety and quality

Use UTC timestamps, validate payload sizes and types, avoid storing secrets by default, bound arbitrary data, and test malformed payloads and duplicate IDs. This platform observes application events; it does not inspect or expose hidden model reasoning.
