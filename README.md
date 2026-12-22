# Agent Black Box

**A self-hosted observability companion for AI models and agents.**

Agent Black Box combines a local dashboard, Python SDK, provider adapters, and a local model gateway. It records explicitly surfaced telemetry so developers can inspect model calls, tool/skill/MCP executions, latency, token usage, errors, and agent traces.

## Current capabilities
- Local FastAPI + SQLite backend and React dashboard.
- Trace explorer, execution timeline, analytics, and near-live refresh.
- Gateway Console with a model playground for Ollama, OpenAI, and custom OpenAI-compatible APIs.
- OpenAI Chat Completions, Anthropic Messages, and Google Gemini provider adapters.
- Explicit sync/async capability instrumentation for skills, MCP tools, connectors, and custom tools.
- Privacy-first gateway telemetry: request/response content and provider credentials are excluded from stored traces.
- Portable Agent Black Box skill with adapters for Codex, Claude Code, Cursor, and GitHub Copilot.

## Install the skill into a coding project (Windows)

From the Agent Black Box repository root:
```powershell
.\skills\agent-black-box\install.ps1 -Target "C:\path\to\your-agent-project" -For all
```

Choose one adapter: `codex`, `claude`, `cursor`, `copilot`, or `generic`. The installer also places a read-only project scanner at `.agent-black-box/inspect_project.py`.

Then ask your coding assistant: **Use the Agent Black Box skill to instrument this project.**

The scanner detects likely provider/framework markers without reading `.env` files or runtime payloads. The assistant must inspect actual call sites before editing, select only supported SDK adapters, add focused tests, and verify trace delivery when the local backend is available. Native discovery varies by assistant and version; for other agents, provide `AGENT_BLACK_BOX.md` as project context.

The skill instruments the developer's own application code. It does **not** silently monitor private ChatGPT, Claude, Gemini, or other consumer-app sessions, and cannot access hidden model reasoning.

## Run locally (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r backend/requirements.txt
py -m pip install -r requirements-dev.txt
py -m uvicorn app.main:app --app-dir backend --reload
```
In another terminal:
```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL and choose **Model gateway** in the sidebar.

## Gateway notes
- Ollama: ensure Ollama is running and the requested model is installed (for example, `ollama pull llama3.2`).
- OpenAI: set `OPENAI_API_KEY` in the same environment as the backend process.
- Custom: supply an OpenAI-compatible base URL and set `BLACKBOX_GATEWAY_API_KEY` in the backend environment when required.
- The initial gateway is non-streaming and intended for local development only. Do not expose the unauthenticated API to the public internet.

See [docs/GATEWAY.md](docs/GATEWAY.md), [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md), and [docs/PORTABLE_SKILL.md](docs/PORTABLE_SKILL.md).