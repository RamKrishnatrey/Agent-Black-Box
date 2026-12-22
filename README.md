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
- **Portable Agent Black Box skill** with setup adapters for Codex, Claude Code, Cursor, and GitHub Copilot, plus a generic guide for other coding assistants.

## Install the skill into any coding project (Windows)

From the Agent Black Box repository root, run the installer and point it at the project you want the coding assistant to instrument:

```powershell
.\skills\agent-black-box\install.ps1 -Target "C:\path\to\your-agent-project" -For all
```

Choose one adapter if preferred: `codex`, `claude`, `cursor`, `copilot`, or `generic`.

The installer adds:
- Codex: `.agents/skills/agent-black-box/SKILL.md`
- Claude Code: `.claude/skills/agent-black-box/SKILL.md`
- Cursor: `.cursor/rules/agent-black-box.mdc`
- GitHub Copilot: `.github/instructions/agent-black-box.instructions.md`
- Generic: `AGENT_BLACK_BOX.md`, a portable guide to attach/reference in other assistants.

Then ask your coding assistant: **"Use the Agent Black Box skill to instrument this project."**

For assistants without a native skill/rules format, provide `AGENT_BLACK_BOX.md` as project context or paste its instructions into the assistant. Native auto-discovery varies by product and version; no single file can guarantee automatic loading in every coding agent.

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

Open the Vite URL and choose **Model gateway** in the sidebar. The playground sends requests to `POST /api/v1/gateway/chat/completions` and displays the response, latency, usage, and trace ID.

## Gateway notes
- Ollama: ensure Ollama is running and the requested model is installed (for example, `ollama pull llama3.2`).
- OpenAI: set `OPENAI_API_KEY` in the same environment as the backend process.
- Custom: supply an OpenAI-compatible base URL and set `BLACKBOX_GATEWAY_API_KEY` in the backend environment when required.
- The initial gateway is non-streaming and intended for local development only. Do not expose the unauthenticated API to the public internet.

See [docs/GATEWAY.md](docs/GATEWAY.md), [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md), and [skills/agent-black-box/SKILL.md](skills/agent-black-box/SKILL.md).

## Tests
```powershell
py -m pytest
cd frontend
npm run build
```
