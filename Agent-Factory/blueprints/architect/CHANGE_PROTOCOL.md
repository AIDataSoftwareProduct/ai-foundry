# OS Change Continuity Protocol
*How Codex, Claude Code, agent-builder, librarian, and future agents avoid context reset.*

```yaml
owner: architect
version: 1.1
installed_at: 2026-06-15T22:34:00+05:30
updated_at: 2026-06-15T22:47:27+05:30
canonical_human_state: markdown
canonical_machine_events: jsonl
generated_indexes_allowed: true
```

## Principle

Every significant OS change must leave the next agent with:

1. the latest state,
2. what changed,
3. why it changed,
4. what files moved,
5. what remains open.

Chat is not durable state. architect's context folder is.

## Significant OS Change

A change is significant when it touches any of:

- meta-agent identity, scope, permissions, tools, memory, evals, or handoff rules
- `ROSTER.md`, `ROADMAP.md`, `WORKFLOWS.md`, `OWNER_PROFILE.md`, or `AGENT_SPEC_TEMPLATE.md`
- agent births, retirements, merges, renames, or role-boundary decisions
- shared infra contracts under `infra/`
- knowledge/memory/tracing/eval protocols
- cross-agent workflows or orchestration rules
- any decision future agents must understand before editing

## Start-Of-Work Ritual

Before broad edits:

1. Read `AGENTS.md` or `CLAUDE.md`.
2. Read `context/BRIEFING.md`.
3. Read `context/HANDOFF.md`.
4. Read `context/CHANGE_PROTOCOL.md`.
5. Read `context/decisions/DECISION_LOG.md`.
6. Run `git status --short --untracked-files=all`.
7. Inspect owner specs relevant to the task.

## End-Of-Work Ritual

Before ending a meaningful OS change:

1. Update `context/HANDOFF.md` with the latest change summary.
2. Copy that handoff into `context/handoffs/HANDOFF-YYYYMMDD-NNN-slug.md`.
3. Append one event to `context/handoffs/HANDOFF_LOG.jsonl`.
4. Update `context/BRIEFING.md` if current state, active work, or open loops changed.
5. Append to `context/decisions/DECISION_LOG.md` and `.jsonl` if a durable decision was made.
6. Create or update `context/runs/ARCH-RUN-*.md` and `.jsonl` for serious planning/eval work.
7. Append `context/memory.md` with short operational memory.
8. Update the changed agent's `CHANGELOG.md` and version files if behavior/spec changed.
9. Validate JSONL/YAML touched by the change.
10. Leave final user response with changed files and verification.

## Storage Model

Markdown is the human source of truth:

- `BRIEFING.md` = current concise state
- `HANDOFF.md` = mutable latest change summary
- `handoffs/*.md` = append-only handoff archive
- `DECISION_LOG.md` = durable decision reasoning
- `memory.md` = operational architect memory
- `runs/*.md` = human run traces

JSONL is the machine-readable append-only stream:

- `DECISION_LOG.jsonl` = decision events
- `handoffs/HANDOFF_LOG.jsonl` = handoff events
- `runs/*.jsonl` = run events
- `portfolio/IDEA_PROMPT_LOG.jsonl` = owner idea prompts

SQLite or dashboards may be added later as generated indexes over these files. They should not become the first canonical store unless the owner explicitly changes the kernel.

## Latest Handoff Schema

```yaml
handoff_id:
updated_at:
updated_by:
scope:
status:
related_run:
related_decision:
archive_path:
trigger:
what_changed:
decision_reasoning:
files_changed:
validation:
open_loops:
next_recommended_move:
```

## Decision Record Schema

```yaml
decision_id:
date:
title:
status:
context:
decision:
rationale:
alternatives_considered:
consequences:
files_changed:
revisit_trigger:
```

## Rule For Databases

Use databases for querying, analytics, dashboards, or generated indexes when volume justifies them. Do not use a database as the only place where decision reasoning lives. The OS must remain inspectable with git, Obsidian, and plain search.
