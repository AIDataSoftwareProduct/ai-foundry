# AI Foundry — rules for agents

This folder is the unified home for all of the owner's work, knowledge, projects, and agents, as AI Foundry plus three factories (map: `factory.json`):

| Layer | Role | Holds |
|---|---|---|
| `Foundry/` | AI Foundry, the coordinator: PM and architect of the whole system. Holds no code | `Vision.md`, `Decisions/`, `Queue/` (maturity queue = roadmap), `Capabilities/` (capability history), `Templates/`, and `Command center/` (the Obsidian dashboard and system view). The whole `AI Foundry` folder is the one Obsidian vault; `.obsidian/` sits at the root |
| `Knowledge-Factory/` | Worker: the full data → information → knowledge lifecycle, kept maintained | The PARA buckets (`0-Inbox`, `1-Projects`, `2-Areas`, `3-Resources`, `5-Archive`), `4-Knowledge/` (the owner's own knowledge notes), `index.md` |
| `Agent-Factory/` | Worker: builds agents | Agent definitions, blueprints, `context/`, `infra/` (runlog, contracts, vault_bridge), `runtimes/` (Agent-Lab, local-llm-harness, langgraph-council) |
| `Software-Factory/` | Enabler (platform team): tooling, scripts, runtime, infra, automation, maintenance. Gatekeeping only for security and safety | `agent-tools/` (gen_wrappers, blueprint restore), `vault-tools/` (context_index, factory_audit, refresh_decisions), `restore.ps1` |

Read `Knowledge-Factory/index.md` first, then `Agent-Factory/LIFECYCLE.md` and `Agent-Factory/context/HANDOFF.md` for agent work. File state wins over chat history.

## Buckets
| Folder | Holds | Agent rule |
|---|---|---|
| `Knowledge-Factory/0-Inbox` | Anything new and unsorted | Triage: peek at content, propose a destination, move only with approval |
| `Knowledge-Factory/1-Projects` | Active work with an end (`Ideators`, `HiKinjo`, `zeroclaw`, `local-llm-harness`, `langgraph-council`, …) | Work inside a project's own folder; follow its own `AGENTS.md` if present |
| `Knowledge-Factory/2-Areas` | Ongoing responsibilities. Career files (CVs) moved to `C:\Users\Asus\Gen Docs\` on 2026-11-28 | Any personal file found anywhere goes to Gen Docs, never into git |
| `Knowledge-Factory/3-Resources` | `Library` (originals: books, courses, practice data — read-only; the loose-PDF collection moved to `C:\Users\Asus\Gen Docs\Library-PDFs` on 2026-11-26), `Notes` (agent-written synthesis & research, incl. `agentic-os-research/`), `Media` | Never edit or rename files in `Library`; write summaries and wiki pages to `Notes` with a link back to the source |
| `Agent-Factory` | The integrated Agent OS (`agents/`, `blueprints/`, `context/`, `tools/`, `LIFECYCLE.md`, `OWNER_PROFILE.md`, `CONCEPTS.md`) | Follow `Agent-Factory/AGENTS.md` and `Agent-Factory/LIFECYCLE.md`; edit `Agent-Factory/agents/<name>/AGENT.md` and run `python Software-Factory/agent-tools/gen_wrappers.py` |
| `Knowledge-Factory/5-Archive` | Inactive things, duplicates, v1 snapshots (`Agentic-OS-v1`), old installers, move logs | Archive, never delete. Append every move to `Knowledge-Factory/5-Archive/_move-log.csv` (`From,To,When`) |
| `Foundry/Command center` | Obsidian command center & context graph (`Agent Foundry.md`, `Views/`, generated reports) | A **view**, not a source of truth. Obsidian setup belongs to the Foundry; other factories don't touch it. Refresh derived indexes via `python "Software-Factory/vault-tools/context_index.py" refresh` after decision/card changes |

## Where things go (one home each)
| Thing | The one place | Not here |
|---|---|---|
| New, unsorted files | `Knowledge-Factory/0-Inbox/` | the command center's `Inbox/`, which is only for quick Obsidian capture notes that link elsewhere |
| Original sources (books, courses) | `Knowledge-Factory/3-Resources/Library/` (read-only) | anywhere else |
| The general PDF collection | `C:\Users\Asus\Gen Docs\Library-PDFs` (off limits) | — |
| Distilled, source-linked knowledge | `Knowledge-Factory/3-Resources/Notes/` | `Knowledge-Factory/1-Projects/`, vault `Notes/` (Obsidian working notes only) |
| What librarian can search | `Agent-Factory/agents/librarian/data/normalized/` (until Phase 2 moves indexing to `Knowledge-Factory/3-Resources/Notes`) | — |
| Personal, financial and ID documents | **`C:\Users\Asus\Gen Docs\` (outside the Factory, DO NOT TOUCH)** | anywhere inside `AI Foundry` |
| Ecosystem decisions, the maturity queue (roadmap), capability history, the vision | `Foundry/` (`Decisions/`, `Queue/`, `Capabilities/`, `Vision.md`), owned by AI Foundry | anywhere else |
| The owner's own knowledge notes | `Knowledge-Factory/4-Knowledge/` | Agents don't write there unless asked |
| Decisions, handoff, runs, evals | `Agent-Factory/context/` and each agent's `evals/` (source of truth) | vault `Decisions/`, `Runs/`, `Blockers/` (generated or summary copies; on conflict, `Agent-Factory` wins) |
| Agent definitions | `Agent-Factory/agents/<name>/AGENT.md` | `.claude/agents`, `.codex/agents` (generated); `Knowledge-Factory/5-Archive` (disabled) |
| A project's code and docs | `Knowledge-Factory/1-Projects/<project>/` | loose files directly in `Knowledge-Factory/1-Projects/` |

## Active Agents (source of truth: `Agent-Factory/agents/`)
| Agent | Does | Maturity | Definition | Blueprint + roadmap |
|---|---|---|---|---|
| `librarian` | Answers from the knowledge base with citations; rebuilds and checks the index | **4 improving** | `Agent-Factory/agents/librarian/AGENT.md` | `Agent-Factory/blueprints/librarian/` |
| `architect` | Frames problems, plans outcomes, writes blueprints (read-only) | **3 evaluated** | `Agent-Factory/agents/architect/AGENT.md` | `Agent-Factory/blueprints/architect/` |
| `agent-builder` | Builds and upgrades agents from approved blueprints (single writer) | 1 blueprint | none yet | `Agent-Factory/blueprints/agent-builder/` |
| `observability` | Records runs and evals, detects drift, feeds ideas back | 1 blueprint | none yet | `Agent-Factory/blueprints/observability/` |

## Off limits
- `C:\Users\Asus\Gen Docs\` holds the owner's personal, financial and ID documents. Agents must never read, search, index, ingest, copy or move anything there unless the owner names a specific file in chat. If you find finance or PII material inside the Factory, stop and tell the owner; don't open it further.

## Conventions
- Bucket names: `N-Name`, no spaces, no `&`. Don't rename buckets — scripts and agents depend on these paths.
- Moving out of `Knowledge-Factory/0-Inbox` or into `Knowledge-Factory/5-Archive` is the normal flow; nothing is ever hard-deleted.
- Wrappers in `.claude/agents/` and `.codex/agents/` (at both Factory root and `Agent-Factory/`) are generated by `python Software-Factory/agent-tools/gen_wrappers.py` — never edit them by hand.
- Python environments: `uv run` inside each project folder; `uv add` for packages; never global `pip install`.
- Layers: data and knowledge go in `Knowledge-Factory`, agent building in `Agent-Factory`, anything that builds, installs or maintains in `Software-Factory`, decisions and the vault setup in `Foundry`. Code finds the root by `factory.json`; never hard-code `C:\Users\...` paths.
