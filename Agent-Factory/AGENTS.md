# Agent Start Protocol

Shared entry point for Claude Code, Codex and other agents. File state wins over chat history.

## Read first (keep it short; open everything else only when needed)
1. `LIFECYCLE.md`: the 8-stage loop every change follows, who owns each stage, maturity levels.
2. `context/HANDOFF.md`: latest state and open loops.

## Agents
| Agent | Does | Maturity | Definition | Blueprint + roadmap |
|---|---|---|---|---|
| librarian | Answers from the knowledge base with citations; rebuilds and checks the index | **4 improving** | `agents/librarian/AGENT.md` | `blueprints/librarian/` |
| architect | Frames problems, plans outcomes, writes blueprints (read-only) | **3 evaluated** | `agents/architect/AGENT.md` | `blueprints/architect/` |
| agent-builder | Builds and upgrades agents from approved blueprints (single writer) | 1 blueprint | none yet | `blueprints/agent-builder/` |
| observability | Records runs and evals, detects drift, feeds ideas back | 1 blueprint | none yet | `blueprints/observability/` |

An agent counts as an agent only from level 2 (it runs). Blueprints are design input, not instructions to follow.

## Other folders (dissolved into Knowledge-Factory buckets, 2026-11-26)
- `runtimes/local-llm-harness/`: project (not an agent). Local-LLM tool-loop harness, uv project.
- `runtimes/langgraph-council/`: LangGraph learning example (uv project).
- `../3-Resources/Notes/agentic-os-research/`: research inbox & `Domain_Map.md`.
- `OWNER_PROFILE.md`: who the owner is and how they like to work. `CONCEPTS.md`: short summary of the design ideas.
- `infra/`: shared infrastructure with 2+ consumers (`vault_bridge/`, `contracts/` schemas + validator, `runlog/` run ledger). See `infra/README.md`.
- `context/`: `HANDOFF.md`, `DECISIONS.md` + `decisions.jsonl` (append-only), `INVENTORY.md`, audits, `decisions-v1/`.

## Working rules
- Agent definitions: edit `agents/<name>/AGENT.md` only, then run `python tools/gen_wrappers.py` (syncs `.claude/agents/*` and `.codex/agents/*` at both `Knowledge-Factory/` and `Agent-Factory/`). Never edit generated wrappers by hand.
- Python: `uv run` inside each project folder; `uv add` for packages; never global pip.
- Every change to an agent is a roadmap item in `blueprints/<agent>/ROADMAP.md` and follows `LIFECYCLE.md`. "Done" needs eval evidence plus a decision record.
- Run `git status --short` before broad edits; don't revert unrelated changes.
- Version control is basic (owner, 2026-11-26): work on `main`, commit each finished item with a clear message, and push to origin once or twice a week. Don't create a branch, PR or push for every change. No CI/CD.
- After a significant change, update `context/HANDOFF.md`.
