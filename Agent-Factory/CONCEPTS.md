# Core Concepts

*The ideas kept from Agentic Project OS v1 (2026-05 → 2026-11). The v1 agents, configs and specs were archived on 2026-11-23 to `Knowledge-Factory\5-Archive\Agentic-OS-v1`. Git history has them too. This file is name-neutral on purpose: the next design picks its own names.*

## 1. Kernel laws (change only with the owner's sign-off)
1. **Local-first, plain files, git.** Markdown is the substrate.
2. **Provenance.** Every claim traces to a source, and every artifact cites where it came from.
3. **Source of truth vs. derived.** Markdown is truth. Databases, indexes and dashboards are disposable projections that can be rebuilt.
4. **Contracts at boundaries.** Handoffs between agents are structured envelopes, never free text.
5. **Selection pressure.** Evals and quality gates decide what survives, and a log records why.
6. **Human at the top.** The owner approves kernel changes, agent births and retirements, and schema migrations.

## 2. Agent design
- **Split agents by the kind of thing they own, not by topic:**
  - **Maker** owns artifacts and acts on the world (builds, edits, ships).
  - **Knower** owns knowledge and facts (ingest, index, retrieve, cite).
  - **Thinker** owns method (applies frameworks to real problems, plans, challenges). It is a thinking partner, not an execution node.
  - Rule of thumb: a framework *as a retrievable object* is knowledge, and a framework *applied to a problem* is method.
- **Optional fourth role, Observer:** traces, provenance lineage, drift and crash diagnosis.
- **Thin agents, shared substrate.** An agent's folder holds spec + working memory + small helpers only. Heavy infra is shared, and project repos live outside agent folders. Test: if the agent were retired, would shared infrastructure be lost? If yes, it's misfiled.
- **No empty seats.** Agents are created when repeated work demands them and retired when evals show they don't earn their context. Keep the roster small (≈7 is the cognitive-load limit).
- **Deterministic vs. reasoning is a property of the spec,** not a folder split.
- **Code retrieval once.** One shared retrieval interface. Agents differ in what they ask, not in how they retrieve.
- **Workflows borrow knowledge, never own it.** A workflow that keeps accumulating unique expertise is a candidate to become an agent.
- **One source per agent.** Define each agent once and generate tool-specific wrappers (Claude Code `.claude/agents/*.md`, Codex `.codex/agents/*.toml`) from it. v1 kept hand-synced copies plus separate specs, and they drifted to only 2–5% similarity.

## 3. Agent spec skeleton
Identity (name, purpose, archetype, why it exists) · Owner calibration (depth, voice, what to always surface) · Mission · Scope (owns / does not own / forbidden) · Resource law (own memory, shared resources, promotion rule) · Tool policy · Inputs · Outputs · Handoff contracts · Evaluation · Pilot (success criteria, failure modes).

## 4. Continuity (so agents don't reset)
- Chat is not durable state. Files are.
- Agents start by reading: entry file (`AGENTS.md`/`CLAUDE.md`) → current briefing → latest handoff → decision log.
- After a significant change, leave behind: the latest state, what changed and why, files moved, open loops and the next move. Use Markdown for people and append-only JSONL for machine events.
- Decision records: id, date, title, context, decision, rationale, alternatives, consequences, revisit trigger.

## 5. Growth and guardrails
- The system should eventually propose its own next agent, schema change or taxonomy update before the owner notices the gap. That's the definition of "working".
- Autonomy and swarms are spec-first. No running autonomous loops or spawners until a safety envelope, budgets, kill criteria and a governance substitute for the human gate are designed.
- Swarm is a deliberate cost-for-capability trade (roughly 15× tokens), not a free win.
- Use a single roadmap format everywhere: As-Is / In Progress / Planned / To-Be.

## 6. Owner profile and working preferences
- **Builder · Operator · Analyst.** Six compounding layers of experience: data foundations → optimization/ML → knowledge systems and language models → end-to-end data/platform product → agentic workflows (now) → business strategy (MBA).
- No corporate lingo. Name the model, the technique, the number.
- Outputs should be runnable and testable, not slideware.
- Lay out the trade-offs and the evidence. The owner decides.
- Provenance always.
- End-to-end or say so: flag solutions that stop before the consumption layer.
- Business value is the final column: every technical artifact ends with the "so what".
