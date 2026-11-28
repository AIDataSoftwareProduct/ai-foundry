# Personal Agent Harness — Plan

See `requirements.md` and `spec.md` for full context. This plan is the build sequence.

## Configuration
- **Artifacts Path**: {@artifacts_path} → `.zenflow/tasks/{task_id}`

## Agent Instructions

Ask the user questions when anything is unclear or needs their input. This includes:
- Ambiguous or incomplete requirements
- Technical decisions that affect architecture or user experience
- Trade-offs that require business context

Do not make assumptions on important decisions — get clarification first.

## Steps

### [ ] Step: Project skeleton, config, and SQLite store
- `pyproject.toml` with deps: anthropic, fastapi, uvicorn, httpx, typer, pydantic
- `harness/config.py` — load `~/.harness/config.toml`, `ANTHROPIC_API_KEY`, `HARNESS_HOME`
- `harness/models.py` — pydantic models for Run, Step, Message, ToolCall, Artifact
- `harness/store.py` — SQLite schema + DAL (create_run, add_step, add_message, add_tool_call, list_runs, get_run, etc.)
- `harness/cli.py` skeleton with `harness init` (creates `~/.harness/`, db, default config)
- Smoke test: `harness init` creates dir + db; `harness runs` returns empty list

### [ ] Step: Anthropic agent loop with tool use + prompt caching
- `harness/agent.py` — `run_agent(messages, system, tools, model, on_event)`; tool-use loop; tracks usage; cache_control on system + skill blocks
- `harness/tools/__init__.py` — registry + dispatch
- `harness/tools/web_fetch.py` — httpx GET, basic HTML→text strip, truncation
- `harness/tools/web_search.py` — wrap Anthropic server-side web_search tool definition
- `harness/tools/code_exec.py` — subprocess with cwd, timeout, captured output
- `harness/tools/file_io.py` — `write_note` within run artifacts dir
- Unit-ish test: a one-shot agent run with `web_fetch` against a known URL returns content + persists tool_call

### [ ] Step: Research orchestrator (plan → gather → synthesize)
- `harness/skills/builtin/research_brief.md` with frontmatter
- `harness/skills/__init__.py` — load skills from builtin + `~/.harness/skills/`
- `harness/orchestrator.py` — `ResearchOrchestrator.run(goal)` and `.followup(run_id, q)`; persist run/steps/messages/artifacts; write `brief.md`
- Wire `harness run "<goal>"` and `harness ask <id> "<q>"` in `cli.py`
- End-to-end test: a small research run produces a brief with sources and is replayable

### [ ] Step: Web dashboard
- `harness/web/server.py` — FastAPI app; routes `/api/runs`, `/api/runs/{id}`, `POST /api/runs`, `POST /api/runs/{id}/ask`
- Background thread runner so HTTP returns immediately
- `harness/web/static/index.html` — vanilla JS list + detail view; 2s polling for active runs
- `harness web` CLI command to start uvicorn on `127.0.0.1`
- Manual test: trigger a run from the dashboard, watch steps populate, view brief

### [ ] Step: Polish, README, and verification
- README with install + quickstart + example session
- `harness show <id>` formats brief + token usage nicely
- Verify success criteria from `requirements.md`: a real research run completes < 5 min with ≥5 cited sources; follow-up shows cache hit
- Note known limitations in README (no MCP yet, no embeddings, etc.)
