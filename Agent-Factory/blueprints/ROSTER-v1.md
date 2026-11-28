# Agent Roster
*Updated 2026-06-21.*

## Design rules

1. **Everything is an agent.** Thinkers, builders, workflow runners — all agents. No artificial category splits. Meta agents live at vault root; domain agents get a folder in `agents/` when summoned.
2. **Meta agents operate on the OS itself** — its knowledge flow, its records, its roster. Callable by every pod, belonging to none.
3. **Domain agents arrive when work demands them.** No empty seats. agent-builder builds them from architect blueprints or owner-approved agent requests using the agent spec template. They get a folder the day they're summoned.
4. **Sub-agents live inside their parent's folder.** DE, DB, DS etc. are sub-folders of a Data Agent — when that agent exists.
5. The roster is **open** (see ROADMAP growth loops): agents spawn when gaps repeat, retire when evals show they don't earn their context.
6. **Deterministic vs thinking is a spec property, not a folder.** Some agents follow strict recipes (workflow-shaped). Some reason and loop. The difference lives in the agent.md spec, not the directory structure.

---

## Meta Agents (operate on the OS itself)

These exist before any domain pod. Every task assembles its own team, and no fixed order is imposed.

### architect — Planning
The owner's thinking shadow. Pure cognition: plans, reasons, challenges, writes blueprints. architect holds and **applies method** — mental models, decision frameworks, logic, critical/analytical thinking — to live problems. It is the **thinker**, not a knowledge store: it *runs* a framework (e.g. scores a decision with RICE), it does not catalogue facts about frameworks (that is librarian). **architect is outside the system** — it never appears in routing, never participates in agent-to-agent handoffs, never touches the blackboard directly. It thinks and hands blueprints down. Period. Folder: `blueprints/architect/`

### librarian — Knowledge
The knowledge spine. Research, indexing, retrieval, chronicle — all knowledge operations. librarian holds **knowledge as retrievable, provenance-clean objects** — facts, claims, entities, edges — across domains (AI, data, product, software, agents, automation, orchestration). It is the **knower**: it *describes* a framework as a stored fact; it does not *apply* it to a decision (that is architect). Sub-roles: research (ingest pipeline with a research front-end), chronicle (documentation discipline), schema curation, quality gate, eval runner. Folder: `librarian/`

### agent-builder — The Agent Building
The only meta agent that **acts on the world** — writes code, runs commands, produces artifacts. Builds, audits, evaluates, upgrades, versions, and maintains agents using source-grounded frontier practices from OpenAI, Anthropic, Cursor, Codex/Claude Code, and other primary agent-builder sources. agent-builder is the **maker**. It is not a generic product-code builder and does not own librarian. It may use librarian output when useful, but librarian is optional context, never a mandatory dependency. Folder: `blueprints/agent-builder/`

> **Note:** local-llm-harness (`local-llm-harness/`) is **not** a roster agent. It is an **innovation project** exploring open/local AI (local-LLM tokenomics). It is tracked in the portfolio (`PRJ-20260621-001`), not here. See "Innovation projects" in `ROADMAP.md`.

### observability — Observability
The observability and lineage watcher. Audits agent execution traces, maps data provenance and DAG lineage, tracks workspace changes/git-state drift, and conducts digital forensics/diagnostics on system failures. Folder: `blueprints/observability/`

---

## Core agent boundary: Maker / Knower / Thinker

The three core agents are split by **what kind of thing each owns**, not by topic. The dividing question is *knowing-how vs. knowing-that vs. doing*:

| Agent | Archetype | Owns | Verb | Question it answers |
|-------|-----------|------|------|---------------------|
| **agent-builder** | Maker | artifacts (code, specs, agents) | **do** | "build it" |
| **librarian** | Knower | knowledge — facts, claims, entities | **recall** | "what do we know?" |
| **architect** | Thinker | method — frameworks, models, logic | **apply** | "how should I reason about this?" |

**The librarian↔architect line (the one that blurs):** a framework can live in either agent depending on its *form*.
- A framework as a **retrievable object** ("RICE = Reach × Impact × Confidence ÷ Effort, from Intercom") is **knowledge → librarian**.
- A framework as an **executable procedure applied to a real problem** ("score these 8 features and tell me what *not* to build") is **method → architect**.

Rule of thumb: **librarian describes; architect runs.** architect's `context/library/frameworks/` stores frameworks as *procedures it executes*, not as encyclopedia entries. When architect's reasoning needs grounding facts, it retrieves them *from* librarian via the `retrieval_context_pack` handoff — it does not hoard them. Conversely, librarian never ranks, decides, or applies judgment to a live problem — it returns evidence with provenance and hands the thinking to architect.

---

## Domain Pods (summoned as work demands)

None alive yet. When a gap repeats, agent-builder builds one from a architect blueprint or owner-approved request. Known domains from the Domain Map:

| Pod | Era | Scope | Notes |
|-----|-----|-------|-------|
| Data | 1+2+4 | DE, DB, DS, Optimization, Analytics | Separate from librarian: Data = operational/analytical; librarian = knowledge |
| AI | 3+5 | Agentic Engineering, LLM, Evals | Own pod — spans Data and Software but is neither |
| Software | — | Architecture, Backend, Frontend, Platform | Platform = orchestration/infra/CI, not meta agents |
| PM | 5 | Specs, Market, UX | Builder voice, not consultant |
| BA | 1–5 | Requirements, Process | Career-long craft |
| Finance | 6 | Corp finance, unit economics, valuation | MBA depth |
| Strategy | 6 | Framing, moats, innovation theses | MBA depth |
| Ops | 2+6 | SCM, throughput, process capability | MBA + Era 2 depth |

Sub-agents within each pod are defined in the pod's `agent.md` when it's built, not here.

---

## Routing sketch

```
ME (+ architect as external thinking partner)
  │
  │ tasks arrive — each assembles its own team, no fixed order
  │
  ├─▶ librarian ───▶ [research | index | chronicle | QA | evals]
  ├─▶ agent-builder ──▶ forges agents from architect blueprints or owner-approved requests
  ├─▶ observability ──▶ audits traces, maps file/data lineage, and diagnoses crashes
  └─▶ [domain pods summoned as needed]
```

---

## Decision log

- **2026-06-11 — AI is a top-level pod, not a sub of Data or Software.** Rationale: distinct craft, spans both pods, active career edge, owns the OS machinery.
- **2026-06-11 — DE/DS stay as sub-agents under Data.** Rationale: tasks arrive spanning both; top layer is for routing; promoting them exceeds coordination saturation.
- **2026-06-11 — Platform disambiguated.** Platform building is an engineering craft under Software, not a label for meta agents.
- **2026-06-15 — Meta agents reduced to three: Mind, Memory, Maker.** architect (thinks — outside the system), librarian (knows, researches, records), agent-builder (builds). librarian_ingest and librarian_chronicle collapsed into librarian sub-roles: research = ingest pipeline; chronicle = documentation discipline. Both already existed as librarian internal roles. 5→3, zero overlap.
- **2026-06-11 — architect is outside the system.** Never in routing, never in agent-to-agent handoffs. The owner's thinking partner, not an execution node.
- **2026-06-11 — Data Agent and librarian are separate.** Data = operational/analytical data (Era 1+2+4). librarian = knowledge data (Era 3). Different crafts, overlap only at shared infra.
- **2026-06-11 — Thin agents, shared substrate, project repos outside.** Agent folder = spec + working memory + helpers ONLY. Heavy infra = system's. Fiefs (project repos) = outside agent folders. Test: "if retired, would the system lose infrastructure?" If yes, misfiled.
- **2026-06-11 — Two-tier resources + retrieval coded once.** Shared + own for everything. One retrieval interface in infra. Private-first, promote on evidence.
- **2026-06-15 — agent-builder↔librarian boundary ratified (SYS-DEC-0001..0005).** (1) librarian owns its own code, sub-roles, schema, evals, and self-maintenance — no agent-builder handoff. (2) Anything knowledge-related is librarian, including its schema curator, which is librarian-pipeline-scoped only (not a system-wide schema authority). (3) agent-builder builds every agent except librarian, plus shared infra with ≥2 consumers; librarian-internal infra promotes to shared only by owner-gated migration. (4) Codename layer killed: librarian_ingest→`librarian_ingestor`, librarian_chronicle→`librarian_chronicler`, agent-builder→agent-builder; functional `dex_` role names kept. (5) Drift reconciled across librarian specs, the Claude wrapper, infra contracts, and architect's handoffs. The one-rule boundary: **librarian owns its pipeline + stack and builds itself; agent-builder builds everything else; architect blueprints both.**
- **2026-06-15 — agent-builder v0.2 agent-forge correction.** agent-builder is specifically the agent builder/maintainer: builds, audits, evaluates, upgrades, versions, and maintains agents. librarian is an independent knowledge agent, not agent-builder's context provider or mandatory memory layer. Any agent, including agent-builder, uses librarian only when relevance, confidence gain, cost/latency, and guardrails justify it.
- **2026-06-15 - architect owns cross-agent continuity.** Codex, Claude Code, agent-builder, librarian, and future local agents start from root `AGENTS.md`/`CLAUDE.md`, then architect's `BRIEFING.md`, `HANDOFF.md`, `CHANGE_PROTOCOL.md`, and decision log. Significant OS changes must leave latest state, decision reasoning, open loops, and version/changelog updates behind.
- **2026-06-15 - agent-builder v0.3 frontier practice grounding.** Serious agent-builder builds, audits, upgrades, tool designs, and eval designs must include a Frontier Practice Basis grounded in current primary sources. agent-builder maintains `frontier_agent_practices.md` and `frontier_source_index.yaml`.
- **2026-06-15 - observability Meta-Agent added to core Roster.** Meta-agent core expanded from 3 to 4: architect (Mind), librarian (Memory), agent-builder (Maker), and observability (Senses/Observability). observability specializes in execution trace analysis, data provenance lineage mapping, git/workspace drift auditing, and crash diagnostics.
- **2026-06-19 — Maker/Knower/Thinker boundary made explicit (ARCH-DEC-20260619-001).** The core-agent split is by *kind of thing owned*, not topic: agent-builder owns artifacts (do), librarian owns knowledge/facts (recall), architect owns method/frameworks (apply). The operative librarian↔architect rule: **librarian describes a framework as a retrievable object; architect runs it as an executable procedure.** architect is method-holder, not knowledge-hoarder; it retrieves grounding facts from librarian rather than storing them. Encoded in ROSTER, BRIEFING, `blueprints/architect/SPEC.md`, `blueprints/librarian/SPEC.md`, and both Claude wrappers. Identity clarification only — no permission/loop/contract change, no version bump (architect v0.4.2 stays reserved for the pending agent-builder regression patch).
- **2026-06-21 — local-llm-harness classified as an innovation project, NOT a roster agent (ARCH-DEC-20260621-003, corrects -002).** local-llm-harness (folder `local-llm-harness/`) is an **innovation project exploring open/local AI** (local-LLM tokenomics — pushing generation onto free on-device models). It is tracked in the portfolio as `PRJ-20260621-001` under program `PGM-20260621-001` (Open/Local AI Innovation), not in the roster. The brief "local-llm-harness as The Executor / 4th archetype" ratification was reverted: Maker/Knower/Thinker stays three agents; agent-builder remains the only agent that acts on the world. The roadmap-format standardization from `ARCH-DEC-20260621-002` stands (applies to agent roadmaps and the local-llm-harness project roadmap alike).
