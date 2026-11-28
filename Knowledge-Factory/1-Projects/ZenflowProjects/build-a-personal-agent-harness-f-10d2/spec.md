# Personal Agent Harness — Technical Spec

## Stack
- **Python 3.11+**
- **anthropic** (SDK) — Claude Opus 4.7 default, Haiku 4.5 for subtasks.
- **fastapi + uvicorn** — local web dashboard.
- **sqlite3** (stdlib) + lightweight DAL — persistence.
- **httpx** — web fetching.
- **typer** — CLI.
- **pydantic** — config + run schemas.
- **tomllib** (stdlib) — config file.

No frameworks like LangChain/CrewAI — the harness *is* the orchestration layer.

## Repo layout
```
harness/
  __init__.py
  config.py            # load ~/.harness/config.toml + env
  store.py             # SQLite schema + DAL (Run, Step, Message, Artifact, ToolCall)
  agent.py             # Anthropic agent loop with tool use + prompt caching
  models.py            # pydantic models (Run, Step, Message, ToolCall, Artifact)
  tools/
    __init__.py        # registry: name -> (schema, handler)
    web_search.py      # uses Anthropic web_search tool (server-side)
    web_fetch.py       # httpx GET, readability extraction (trafilatura optional, fall back to raw)
    code_exec.py       # python subprocess, isolated cwd, timeout
    file_io.py         # read/write within run artifacts dir
  skills/
    __init__.py        # discover *.md in ~/.harness/skills + builtin/
    builtin/
      research_brief.md
  orchestrator.py      # ResearchOrchestrator: plan -> gather -> synthesize -> persist
  cli.py               # typer commands: run, runs, show, ask, web
  web/
    server.py          # FastAPI app
    static/index.html  # single-page UI (vanilla JS, polls /api/runs)
pyproject.toml
README.md
```

## Data model (SQLite)

```sql
CREATE TABLE runs (
  id TEXT PRIMARY KEY,
  goal TEXT NOT NULL,
  status TEXT NOT NULL,           -- queued | running | done | error
  created_at TEXT NOT NULL,
  finished_at TEXT,
  brief_path TEXT,                 -- relative path under runs/<id>/
  error TEXT,
  total_input_tokens INTEGER DEFAULT 0,
  total_output_tokens INTEGER DEFAULT 0,
  total_cache_read INTEGER DEFAULT 0
);
CREATE TABLE steps (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  idx INTEGER NOT NULL,
  kind TEXT NOT NULL,              -- plan | gather | synthesize | followup
  summary TEXT,
  created_at TEXT NOT NULL
);
CREATE TABLE messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  step_id INTEGER,
  role TEXT NOT NULL,              -- system | user | assistant | tool_result
  content_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE tool_calls (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  step_id INTEGER,
  tool_name TEXT NOT NULL,
  input_json TEXT NOT NULL,
  output_json TEXT,
  duration_ms INTEGER,
  created_at TEXT NOT NULL
);
CREATE TABLE artifacts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  kind TEXT NOT NULL,              -- source | brief | note
  path TEXT NOT NULL,              -- relative to runs/<id>/
  meta_json TEXT,
  created_at TEXT NOT NULL
);
```

## Agent loop (`agent.py`)

```python
def run_agent(messages, system, tools, model="claude-opus-4-7",
              max_iters=20, on_event=None) -> AgentResult: ...
```

- Uses `client.messages.create` with `tools=` and `tool_choice={"type":"auto"}`.
- **Prompt caching**: system prompt and skill blocks marked `cache_control={"type":"ephemeral"}`.
- Loops on `stop_reason == "tool_use"`: dispatches each tool call to the registry, appends `tool_result` blocks, re-calls.
- Emits events (assistant text, tool_call, tool_result) to `on_event` for persistence.
- Tracks usage: `input_tokens`, `output_tokens`, `cache_read_input_tokens`.

## Orchestrator flow (`orchestrator.py`)

`ResearchOrchestrator.run(goal)`:

1. **Plan** (Opus) — produce `{sub_questions: [...], search_queries: [...]}`. JSON-only response.
2. **Gather** (Opus, with `web_search` + `web_fetch` tools, max ~15 iters) — agent collects sources, writes excerpts to `runs/<id>/sources/*.md`.
3. **Synthesize** (Opus) — compose `brief.md` (TL;DR, findings, citations, open questions). Persist as artifact.
4. **Mark run done**, record token totals.

`ResearchOrchestrator.followup(run_id, question)`:
- Loads prior messages from DB, appends new user turn, re-runs agent — prompt cache should hit on system + early turns.

## Tools

| name | schema in | description |
|---|---|---|
| `web_search` | `{query: str, max_results?: int}` | Calls Anthropic's server-side web search (`{"type":"web_search_20250305"}`) — pass through results. |
| `web_fetch` | `{url: str}` | httpx GET with 10s timeout; strip to readable text; truncate at 25k chars; save to sources/. |
| `code_exec` | `{code: str, timeout_s?: int}` | Run Python in subprocess with cwd = run artifacts dir; capture stdout/stderr. |
| `write_note` | `{filename: str, content: str}` | Write a file to `runs/<id>/notes/`. |

## Skills (`skills/`)

- A skill is a markdown file with optional frontmatter:
  ```
  ---
  name: research_brief
  description: Plan-gather-synthesize a research brief
  tools: [web_search, web_fetch, write_note]
  model: claude-opus-4-7
  ---
  <system prompt body>
  ```
- Loaded at startup; orchestrator picks `research_brief` for v1. Skills become user-extensible later.

## CLI (`cli.py` via typer)

- `harness run "<goal>" [--skill research_brief]` → prints run id, streams step events to stderr, prints brief path.
- `harness runs [--limit 20]` → list recent runs.
- `harness show <id>` → prints brief + step summary + token totals.
- `harness ask <id> "<question>"` → follow-up; appends to run.
- `harness web [--port 8765]` → starts dashboard at `http://127.0.0.1:8765`.

## Web dashboard

- `GET /api/runs` → list.
- `GET /api/runs/{id}` → run + steps + tool_calls + brief markdown.
- `POST /api/runs` `{goal}` → kicks off run in a background thread; returns id.
- `POST /api/runs/{id}/ask` `{question}` → follow-up.
- `GET /` → static HTML, vanilla JS, polls every 2s while a run is `running`.

## Config (`~/.harness/config.toml`)

```toml
[models]
default = "claude-opus-4-7"
cheap = "claude-haiku-4-5-20251001"

[limits]
max_agent_iters = 20
fetch_timeout_s = 10
brief_max_sources = 12

[web]
host = "127.0.0.1"
port = 8765
```

Env: `ANTHROPIC_API_KEY` (required), `HARNESS_HOME` (override `~/.harness`).

## Open questions for later
- Switch fetch from raw HTML strip to `trafilatura`? Probably v1.1.
- MCP tool integration — straightforward via `tools/mcp.py` adapter once first user task is solid.
- Embedding store for cross-run knowledge — only after we have ≥10 runs and feel the pain.
