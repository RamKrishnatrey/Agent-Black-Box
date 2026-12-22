<div align="center">

# ◼ AGENT BLACK BOX

### SEE WHAT YOUR AGENTS ACTUALLY DO.

**Local-first observability for AI models, agents, tools, skills and MCP.**

<img src="https://img.shields.io/badge/ACTIVE%20DEVELOPMENT-a8b8aa?style=for-the-badge&labelColor=202625" />
<img src="https://img.shields.io/badge/LOCAL--FIRST-879b91?style=for-the-badge&labelColor=202625" />

[The idea](#-the-idea) · [Features](#-inside-the-black-box) · [Get started](#-get-started) · [Skill](#-the-agent-black-box-skill) · [Roadmap](#-roadmap)

<br/>

> Your agent is doing more than generating text.  
> Black Box helps you see the execution behind the answer.

</div>

---

## ◼ The idea

AI agents are becoming more capable — and harder to understand.

A single run can involve model calls, tool executions, skills, MCP servers, connectors, retries and failures. Without observability, debugging becomes guesswork.

**Agent Black Box gives developers one place to inspect that execution.**

- **Observe** — inspect traces, events, model calls and capability execution.
- **Understand** — analyze latency, token usage, errors and run outcomes.
- **Compare** — build toward comparing models and agent versions using recorded evidence.
- **Own your data** — run locally with SQLite and keep telemetry under your control.

## ◼ Inside the Black Box

| Surface | What it does |
|---|---|
| **Observer dashboard** | Trace explorer, execution timeline, status filters and analytics |
| **Model Gateway** | Local playground for Ollama, OpenAI and custom OpenAI-compatible providers |
| **Python SDK** | Record traces and explicitly instrument application capabilities |
| **Provider adapters** | Instrument supported OpenAI, Anthropic and Gemini API surfaces |
| **Capability tracking** | Record skills, tools, MCP tools and connectors |
| **Portable skill** | Help coding assistants add Black Box instrumentation to a project |

### The execution path

```text
 YOUR AI APPLICATION
      ├── Model calls ── OpenAI / Claude / Gemini / Ollama
      ├── Skills & tools ── Functions / MCP / Connectors
      ▼
 ┌──────────────────────────────┐
 │         BLACK BOX SDK        │
 │  Explicit, privacy-first     │
 │       instrumentation        │
 └──────────────┬───────────────┘
                ▼
 ┌──────────────────────────────┐
 │      LOCAL BACKEND            │
 │       FastAPI + SQLite        │
 └──────────────┬───────────────┘
                ▼
 ┌──────────────────────────────┐
 │     OBSERVER DASHBOARD        │
 │ Traces · Events · Analytics   │
 │        Gateway Console        │
 └──────────────────────────────┘
```

## ◼ The Model Gateway

Experiment with models from one local interface:

- Choose a provider and model.
- Configure system instructions, prompts and generation settings.
- Send a request through the local gateway.
- Inspect the response, latency, token usage and associated trace.

**Playground providers:** Ollama, OpenAI and custom OpenAI-compatible endpoints.

<sub>Gateway requests are currently non-streaming. Provider credentials must be configured in the backend environment. The local development API is not intended to be exposed publicly without authentication and hardening.</sub>

## ◼ The Agent Black Box Skill

**Bring observability into the coding workflow.**

The portable skill guides a coding assistant through inspecting a developer's own project, identifying likely providers and frameworks, selecting supported integrations, adding instrumentation and tests, and checking trace delivery.

| Coding assistant | Project integration |
|---|---|
| OpenAI Codex | `.agents/skills/agent-black-box/` |
| Claude Code | `.claude/skills/agent-black-box/` |
| Cursor | `.cursor/rules/` |
| GitHub Copilot | `.github/instructions/` |
| Other assistants | `AGENT_BLACK_BOX.md` project guide |

### Install on Windows

Run from the Agent Black Box repository root:

```powershell
.\skills\agent-black-box\install.ps1 -Target "C:\path\to\your-agent-project" -For all
```

Then ask your coding assistant:

> Use the Agent Black Box skill to instrument this project.

The installer also places a read-only project reconnaissance helper at `.agent-black-box/inspect_project.py`. It scans source and dependency markers for likely providers/frameworks; the assistant must inspect actual call sites before editing.

**Important:** the skill modifies the developer's application code. It is not a hidden monitor and cannot read private ChatGPT, Claude Desktop, Gemini or other consumer-app sessions, nor hidden model reasoning. Native skill discovery varies by assistant and version.

## ◼ Get started

### 1. Clone the repository

```powershell
git clone https://github.com/RamKrishnatrey/Agent-Black-Box.git
cd Agent-Black-Box
```

### 2. Start the backend

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r backend/requirements.txt
py -m pip install -r requirements-dev.txt
py -m uvicorn app.main:app --app-dir backend --reload
```

Backend: `http://127.0.0.1:8000` · API docs: `http://127.0.0.1:8000/docs`

### 3. Start the dashboard

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (typically `http://localhost:5173`).

### 4. Try a local model

Install and start [Ollama](https://ollama.com/), then:

```powershell
ollama pull llama3.2
```

Open **Model gateway**, select Ollama and `llama3.2`, enter a prompt and run it.

For OpenAI, configure `OPENAI_API_KEY` in the same environment as the backend. API usage is billed separately by the provider.

## ◼ Instrument your own agent

The Python SDK lives in `sdk/`. Current integration surfaces include:

- OpenAI Chat Completions adapter.
- Anthropic Messages adapter.
- Gemini generate-content adapter.
- Sync and async capability instrumentation for skills, tools, MCP tools and connectors.

Read the actual SDK interfaces and examples before integrating. Provider adapters do not imply support for every endpoint, streaming mode or agent framework.

**Guides:** [Integrations](docs/INTEGRATIONS.md) · [Gateway](docs/GATEWAY.md) · [Portable skill](docs/PORTABLE_SKILL.md) · [Product vision](docs/PRODUCT_VISION.md)

## ◼ Privacy by design

- Payload capture is disabled by default in capability instrumentation.
- Gateway traces exclude prompt and response content by default.
- Provider API keys stay with the provider client/backend environment; never put them in trace metadata.
- Instrument only application activity the developer explicitly exposes.
- Keep local development endpoints private. The current API is not a hardened public service.

## ◼ Built with

<img src="https://img.shields.io/badge/Python-FastAPI-879b91?style=flat-square&labelColor=202625" />
<img src="https://img.shields.io/badge/Storage-SQLite-879b91?style=flat-square&labelColor=202625" />
<img src="https://img.shields.io/badge/Frontend-React%20%2B%20Vite-879b91?style=flat-square&labelColor=202625" />
<img src="https://img.shields.io/badge/SDK-Python-879b91?style=flat-square&labelColor=202625" />

## ◼ Roadmap

- [x] Local trace ingestion and storage
- [x] Trace explorer and event timeline
- [x] Basic analytics
- [x] Capability metadata for skills, tools, MCP and connectors
- [x] OpenAI, Anthropic and Gemini adapter foundations
- [x] Local model gateway playground
- [x] Portable coding-assistant skill and installer
- [ ] Live event streaming and richer in-progress trace updates
- [ ] Deeper nested agent execution views
- [ ] Streaming gateway responses
- [ ] Model and agent comparison workflows
- [ ] Authentication, security hardening and release packaging

## ◼ Contributing

Ideas, issues and contributions are welcome.

1. Check the [open issues](https://github.com/RamKrishnatrey/Agent-Black-Box/issues).
2. Open an issue describing the problem or proposed improvement.
3. Keep changes focused and add tests for behavior changes.
4. Never commit API keys, credentials, private prompts or sensitive trace payloads.

## ◼ Project status

Agent Black Box is under active development. Interfaces and integrations may change. Roadmap items are planned rather than implemented unless explicitly listed as complete.

---

<div align="center">

### SEE THE EXECUTION. NOT JUST THE ANSWER.

**AGENT BLACK BOX** · Local-first AI observability

<sub>Built for developers who want to understand what happens inside their agents.</sub>

</div>
