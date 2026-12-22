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
- **Agent Black Box Claude Code skill**: a reusable skill that helps Claude Code instrument a developer's own agent project with Black Box.

## Use the Claude Code skill

Copy `skills/agent-black-box/` into your project's `.claude/skills/agent-black-box/` directory. Claude Code can then use the skill when you ask it to instrument or debug Agent Black Box observability.

```powershell
# Run from the root of the agent project you want to instrument.
New-Item -ItemType Directory -Force .claude/skills/agent-black-box | Out-Null
Copy-Item -Recurse -Force C:\path\to\Agent-Black-Box\skills\agent-black-box\* .claude\skills\agent-black-box\
```

Then ask Claude Code: `Use the agent-black-box skill to instrument this project.`

The skill is an instruction package for Claude Code; it edits the target application's code to add explicit instrumentation. It does **not** silently monitor Claude Code, Claude Desktop, ChatGPT, or Gemini sessions, and it cannot access hidden model reasoning.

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
