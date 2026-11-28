# Personal Agent Harness — Requirements

## Purpose
A local-only Python harness for orchestrating AI agents that do **research and knowledge work** (AI / ML / agentic / BA-style). Single user, runs on the owner's machine.

## v1 Primary Workflow — Research Brief
Given a research question, the harness should:
1. Plan sub-questions / search angles.
2. Gather sources via web search + targeted fetch of pages.
3. Extract relevant excerpts + citations.
4. Synthesize a structured brief (summary, key findings, open questions, citations).
5. Allow follow-up Q&A over the gathered context.

## Capabilities
- **LLM reasoning** via the Anthropic SDK (Claude Opus 4.7 default for planning/synthesis; Haiku 4.5 for cheap subtasks).
- **Code execution** sandboxed locally for data/analysis subtasks (Python subprocess, working dir per run).
- **Web tools**: search + fetch.
- **File tools**: read/write within the run's artifacts directory.
- **Skills registry**: markdown-defined skills (instructions + allowed tools), discovered at startup.
- **Prompt caching** on the system prompt + skill definitions to keep cost down across iterations.
- **MCP tool support** (deferred to v1.1 unless trivial — start with built-in tools).

## Surfaces
- **CLI**: `harness run "<goal>"`, `harness runs`, `harness show <id>`, `harness ask <id> "<follow-up>"`.
- **Web dashboard** (FastAPI + single HTML page): list runs, view a run's steps/messages/artifacts, kick off a new run, ask follow-ups.

## Persistence
- SQLite at `~/.harness/harness.db`.
- Tables: `runs`, `steps`, `messages`, `artifacts`, `tool_calls`.
- Artifacts (briefs, fetched pages) on disk under `~/.harness/runs/<run_id>/`.

## Non-goals (v1)
- Multi-user / auth / remote deployment.
- Streaming UI updates (polling is fine).
- Vector DB / embeddings — defer; full-text search over run artifacts is enough.
- Scheduled / cron-triggered runs (Zenflow already covers that).

## Constraints
- **Local only.** Bind FastAPI to `127.0.0.1`.
- **Python 3.11+**.
- **Anthropic API key** read from env (`ANTHROPIC_API_KEY`).
- Config at `~/.harness/config.toml` (model overrides, default tools).

## Success criteria for v1
- `harness run "Compare LangGraph vs CrewAI for agentic orchestration"` produces a brief with ≥5 cited sources in under 5 minutes.
- Same run is visible + replayable from the web dashboard.
- Follow-up `harness ask <id> "what about LlamaIndex?"` re-uses cached run context (prompt cache hit).
