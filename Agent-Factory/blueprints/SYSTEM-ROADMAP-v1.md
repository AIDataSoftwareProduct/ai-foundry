# Agentic Project OS — Roadmap
*Current state → To-Be. Updated 2026-06-20.*

## Vision

A personal multi-agent operating system: one human (builder–operator–analyst) directing a team of specialist agents that research, analyze, design, build, and document across my domains (see [[Domain_Map]]). Knowledge flows in continuously, gets structured, and comes back out as product artifacts, analyses, and working software.

librarian is **one agent in this system** — the knowledge librarian. It is not the system.

---

## CURRENT STATE (as-is)

### Layer 1 — Knowledge substrate
| Component | State |
|---|---|
| `Knowledge/Inbox/` | 4 items, never processed |
| `Knowledge/` | Domain Map only; no processed notes yet |
| `Library/` shelf (outside vault) | ~80 raw sources, sorted by theme, not connected to the vault |
| librarian (knowledge librarian) | **Operational.** 4 sources indexed, claims/entities/edges with provenance, SQLite index, QA gate, chronicle. Folder: `librarian/` |

### Layer 2 — Agent team
| Agent | State |
|---|---|
| architect (Planning) | Spec written, boot-tested (3/3 passed 2026-06-11). Rich context: frameworks, templates, rubrics, run traces, portfolio, and cross-agent continuity briefing/handoff protocol. Outside the system. |
| librarian (Knowledge) | Partially operational: 4 sources indexed, QA gates, chronicle, internal roles. Re-knighted under v0.2.x; librarian is independent optional context, not agent-builder dependency. |
| agent-builder (Agent Building) | v0.3.0 spec written with frontier practice grounding, playbook, registry, prompt/tool/eval/guardrail standards. First pilot pending: audit architect v0.4.1 using source-grounded practices. |
| observability (Observability) | v0.1.0 spec written. Scaffolding created. First pilot pending: parse existing run logs and compile unified run metrics. |
| Domain pods (Data, AI, Software, PM, BA, Finance, Strategy, Ops) | No folders, no specs, no working agents. Summoned as work demands — no empty seats. |

### Layer 3 — Orchestration
| Component | State |
|---|---|
| Workflows | One seed file (`librarian/LangGraph/council_of_llms.py`), not wired to anything |
| Orchestrator / routing | Doesn't exist; I am the orchestrator manually |
| Scheduled automation | None |

### Layer 4 — Output
| Component | State |
|---|---|
| `Knowledge/Templates/` | Empty |
| Produced artifacts | Scattered (CV docs, research reports in Library), not generated through the OS |

### Infrastructure
- Vault = private git repo on `main` (local only, **no backup remote**)
- Public librarian repo nested inside with own history + CI ✅
- Research foundations are strong: PKM theory doc + 23-persona multi-agent architecture doc ✅

**Honest summary: this is a knowledge-indexing experiment with an org chart of empty seats. ~90% of built capability sits in one agent (librarian); the product half of "Agentic Project OS" doesn't exist yet.**

---

## TO-BE (target: a self-evolving system, not a fixed team)

The end state is **not** a five-agent org chart. It is a small **kernel of invariants** plus **growth loops** that let the system extend itself — new agents, new schema, new frameworks, new knowledge — under governance. The five named agents are only the *seed roster*. Scope is open-ended by design; what is fixed is the kernel.

### The kernel (what never changes without my sign-off)

1. **Local-first, plain files, git** — the substrate
2. **Provenance** — every claim traces to a source; every artifact cites the blackboard
3. **Source-of-truth vs derived** — markdown is truth; databases/indexes are disposable projections
4. **Contracts at boundaries** — agent handoffs are structured envelopes, never free text
5. **Selection pressure** — evals and quality gates decide what survives; the chronicle records why
6. **Human at the top** — I approve kernel changes, agent births/retirements, and schema migrations

### The growth loops (how it evolves itself)

```
            ┌──────────────────────────────────────────────┐
            │              ME (governor)                    │
            │   approves births, retirements, migrations    │
            └──────┬───────────────────────────▲───────────┘
                   │ intent                    │ proposals
            ┌──────▼────────┐          ┌───────┴────────┐
            │  Orchestrator  │ detects  │  Meta-agents    │
            │ routes + scales│ gaps ───▶│  agent_smith:   │
            └──────┬────────┘          │   drafts new     │
                   │                    │   agent specs    │
        ┌──────────┼──────────┐        │  schema_curator: │
        ▼          ▼          ▼        │   evolves schema │
   [ agent ]  [ agent ]  [ agent ]     │  taxonomist:     │
    roster is open — agents are        │   evolves Domain │
    spawned from a template when       │   Map            │
    a gap repeats, retired when        └───────┬────────┘
    evals show they don't earn                 │ maintains
    their context                              ▼
            ┌──────────────────────────────────────────────┐
            │            BLACKBOARD (the vault)             │
            │  notes · entities · claims · edges · decisions│
            │  frameworks · templates · agent specs · evals │
            │  — agent specs and schema live HERE as data,  │
            │    so the system can read and rewrite itself  │
            └──────────────────────────────────────────────┘
```

**Loop 1 — Knowledge:** inbox → normalize → claims/entities → index → retrieval → synthesis → *new questions back into the inbox*. The corpus compounds.

**Loop 2 — Agents:** orchestrator notices a recurring task with no owner → `agent_smith` drafts a spec from the agent template → I approve → agent joins the roster → its evals run continuously → underperformers get revised or retired. The team grows with the work, not with a plan.

**Loop 3 — Schema/ontology:** repeated metadata patterns → curator proposes promotion (librarian's existing "metadata first, promote on evidence" rule, generalized to the whole OS) → migration recorded in the chronicle. The Domain Map itself is versioned data with the same rule: *when a note doesn't fit the tree, the tree changes.*

**Loop 4 — Capability:** new frameworks/tools/models enter as inbox sources → get evaluated against current stack (stack_keeper pattern) → adopted with an explicit reason or rejected with one. Nothing enters silently.

### Stability–plasticity guardrails (so it evolves without dissolving)

- Births/retirements/migrations are **proposals**, never silent mutations — human-gated, chronicled
- Evals are the selection pressure: an agent or schema change that doesn't improve outcomes gets rolled back (git makes every evolution reversible)
- Quarterly drift review compares the map to the territory — the anti-Cyc, anti-ontology-drift ritual
- Cognitive load bound: if *I* can't hold the roster in my head (~7 active agents), consolidate into pods before adding more

### The core Four (Mind, Memory, Maker, Senses)

- **architect** — the owner's thinking shadow. Plans, reasons, challenges. Outside the system — never in routing, never in agent-to-agent handoffs.
- **librarian** — the knowledge spine. Research, indexing, retrieval, chronicle. librarian_ingest (research) and librarian_chronicle (chronicle) collapsed into librarian as sub-roles — they were never independent capabilities.
- **agent-builder** — the agent forge. Turns architect blueprints or owner-approved requests into agent specs, prompts, tools, evals, guardrails, registries, and upgrade patches. It builds agents, not a forced dependency graph around librarian.
- **observability** — the observability engine. Audits run logs, builds file-provenance graphs, detects codebase/registry drift, and diagnoses system crashes.

Domain pods (Data, AI, Software, PM, BA, Finance, Strategy, Ops) are defined in `ROSTER.md` and get summoned into `agents/` as work demands — not pre-built. Every task assembles its own agent team in its own order; there is no hardcoded execution sequence.

---

## Per-Agent Roadmaps

**Standard roadmap format — this master roadmap and every agent roadmap use the same four-part structure:**

1. **Current State (As-Is)** — what exists and works today
2. **In Progress** — what is actively being worked now
3. **Planned Improvements** — committed/queued next work
4. **Future State (To-Be)** — the target end state

*(In this master file: "CURRENT STATE (as-is)" and "TO-BE" sections below cover As-Is/To-Be at the OS level; the In-Progress rollup is here; "THE PATH" + "RESEARCH TRACKS" are the planned improvements.)*

**Each agent owns its own roadmap** for its individual trajectory, in the same format. When a new agent is summoned, it gets a `ROADMAP.md` in its home folder and a row here.

| Agent | Role | Own roadmap | In Progress (now) |
|---|---|---|---|
| architect | Planning | [`blueprints/architect/ROADMAP.md`](blueprints/architect/ROADMAP.md) | Theory/blueprints for Research Tracks A & B |
| librarian | Knowledge | [`librarian/docs/ROADMAP.md`](librarian/docs/ROADMAP.md) | Top-10 Library ingest + facet-tagging |
| agent-builder | Building | [`blueprints/agent-builder/ROADMAP.md`](blueprints/agent-builder/ROADMAP.md) | Pending architect v0.4.2 upgrade patch |
| observability | Observability | [`blueprints/observability/ROADMAP.md`](blueprints/observability/ROADMAP.md) | First pilot: unified run-metrics from run logs |
| Domain pods | Summoned | — | Roadmap created the day the pod is forged (no empty seats) |

### Innovation Projects (not roster agents)

R&D projects with their own roadmaps, tracked in the portfolio — they explore capabilities that may *inform* agents but are not themselves agents.

| Project | Theme | Roadmap | Portfolio | In Progress (now) |
|---|---|---|---|---|
| local-llm-harness | Open / local AI — local-LLM tokenomics | [`local-llm-harness/ROADMAP.md`](local-llm-harness/ROADMAP.md) | `PRJ-20260621-001` | v0.2 DoD: one task end-to-end at zero cloud tokens |

---

## THE PATH (as-is → to-be)

### Phase 0 — Foundation hygiene *(this week)*
1. ~~Fix Inbox README~~ (resolved: inbox merged into Knowledge/Inbox/)
2. Private GitHub remote for the vault — backup before building more
3. Note frontmatter standard (facets from Domain Map, type, status, source)

### Phase 1 — The core Three alive *(week 1–2)*
4. Write the **agent spec template** (persona, tool allowlist, I/O contract, escalation rules, eval criteria, owner calibration) — every future agent instantiates it
5. architect spec finalized + boot-tested ✅ (passed 3 tests 2026-06-11)
6. ~~librarian rebuild under the new spec format~~ ✅ (2026-06-15; v0.2.0 — absorbs research as `librarian_ingestor` + chronicle as `librarian_chronicler`; boundary ratified SYS-DEC-0001..0005)
7. agent-builder spec written and first pilot. *(agent-builder v0.3 spec created as source-grounded agent forge. Stale pilot "build the shared infra" retired: librarian owns its own infra, one consumer — SYS-DEC-0003. Current agent-builder pilot: audit architect v0.4.1 with frontier practice basis and produce upgrade patch/readiness verdict.)*

### Phase 2 — The product spine *(week 2–4)*
7. Write **02_Product_Owner_Agent** (persona + contracts)
8. Fill `Knowledge/Templates/`: PRD, research brief, ADR, competitive brief, synthesis memo
9. First end-to-end product loop: Research Agent gathers → Product Owner drafts a PRD from template + blackboard. **This is the moment the OS becomes a *product* OS.**

### Phase 3 — First domain pods, summoned by work *(month 2)*
10. Whichever domain pods actual tasks demand — agent-builder builds them from architect blueprints or owner-approved requests using the agent spec template
11. Handoff envelopes between agents (versioned, structured — per research doc)
12. Feed the blackboard: top 10 Library sources ingested via librarian, facet-tagged
13. agent-builder absorbs agent-building duty: watches for recurring unowned tasks, drafts new agent specs for owner approval — the roster stops being hand-built here

### Phase 4 — Orchestration *(month 2–3)*
13. Orchestrator agent: takes my intent, routes to the right specialist, scales effort to task size
14. LangGraph pipeline for the ingest flow (watch inbox → normalize → extract → human-approve → index)
15. Scheduled weekly: QA, eval run, "what entered the OS this week" digest

### Phase 5 — Compounding *(month 3+)*
16. Hybrid retrieval (FTS + embeddings) once corpus >30 sources — not before
17. Eval suite per agent (retrieval quality, artifact quality, grounding)
18. Quarterly drift review: Domain Map vs reality, schema review, agent performance

---

## RESEARCH TRACKS — Autonomy & Swarm *(spec-first, parallel to the build path)*

*Added 2026-06-20 (`ARCH-DEC-20260620-001`). These are **theory + implementation-spec tracks**, explicitly **not gated on running code**. The deliverable is a complete, defensible design — autonomy and swarm theory, architecture, contracts, guardrails, and eval specs — that can be implemented later if/when justified. They sit outside the numbered phases on purpose: the build path (Phases 0–5) does not depend on them, and they do not require the OS to be "finished" first.*

*Strategic note: these two tracks target the OS's three weakest layers from the 2026-06-20 frontier blueprint scoring — **Loop Engineering (L7), Kernel lifecycle (L1), and Orchestration (L4)** — i.e. exactly the "running operating system" gaps, addressed spec-first.*

### Track A — Autonomous Agents *(Loop Engineering, L7)*

Closed observe→plan→act→observe loops that run against a goal and self-terminate, without a human in the seat each step. Today this is **forbidden by kernel law** (architect: "do not run a closed loop without owner approval"; local-llm-harness has only an inner `tool_loop`). This track designs the **governed exception**.

Spec scope:
- **Theory:** autonomy-level taxonomy (supervised → checkpointed → bounded-autonomous → continuous); termination & kill criteria; the safety envelope for unsupervised operation; where this collides with the "human at the top" kernel invariant and how a governed exception is defined.
- **Implementation specs:** outer-loop architectures (goal-driven, schedule-driven, event-driven, queue-driven); checkpoint/restore; token/cost budget governance; human-escalation gates; loop observability requirements (depends on observability).
- **Owner:** architect (theory/blueprint) → agent-builder (implementation spec). **Gate:** a complete autonomy spec + a single worked reference design (e.g. a bounded goal-loop) exist and pass architect review. **Stop condition:** stop if it drifts into building a running autonomous system before the spec + safety envelope are approved, or if it tries to weaken the human-at-the-top kernel law without an explicit owner decision.

### Track B — Agent Spawner / Swarm *(Kernel lifecycle L1 + Orchestration L4)*

A meta-capability that **spawns agents at runtime** (from templates/blueprints) and **coordinates many of them** (orchestrator-worker, parallel fan-out, swarm topologies). This is the runtime evolution of agent-builder and of the existing "Loop 2 — Agents / `agent_smith`" growth loop, plus the missing kernel lifecycle manager.

Spec scope:
- **Theory:** spawn-vs-reuse decision rules; swarm topologies (star/hierarchical/peer); coordination & consensus on the shared blackboard; failure isolation; the cost model (Anthropic's ~15× token caveat — swarm is a deliberate cost-for-capability trade, not a free win).
- **Implementation specs:** lifecycle manager (spawn / schedule / pause / resume / kill); a run registry; concurrency caps; the spawner contract; how swarm output reconciles back through librarian/handoff contracts.
- **Governance tension to resolve:** swarm spawns agents faster than the "~7 agents I can hold in my head" cognitive-load bound and the human-gated-births rule allow — so this track must design an **automated governance substitute** (budgets, registries, auto-retirement) for the human gate it bypasses.
- **Owner:** architect (theory/blueprint) → agent-builder (implementation spec). **Gate:** a complete spawner + swarm spec with the lifecycle contract and governance-substitute design exists and passes architect review. **Stop condition:** stop if it spawns real swarms before the governance substitute is specified, or collapses into an uncontrolled multi-agent system that violates cost/cognitive-load bounds.

*Both tracks are captured in the portfolio as `PGM-20260620-001` (program), `PRJ-20260620-001` / `PRJ-20260620-002` (projects), and `IDEA-20260620-001` / `IDEA-20260620-002`.*

---

### Definition of "working"
- I ask one thing; the right agent(s) handle it; the result lands in the vault as a citable artifact
- Inbox empties weekly without willpower
- A PRD or analysis starts from retrieval + template, never a blank page
- Losing this laptop loses nothing
- **The system proposes its own next agent, schema change, or taxonomy update before I notice the gap myself** — that's the moment it's genuinely self-evolving
