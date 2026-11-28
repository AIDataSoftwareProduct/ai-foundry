# agent-builder Memory

## Entries

### 2026-06-15 - First agent-builder pilot completed against architect v0.4.1

- **Trigger:** owner invoked `@agent-agent-builder audit architect v0.4.1`.
- **Decision/change:** agent-builder completed Audit Mode against architect v0.4.1 using the frontier practice basis. architect was scored `8.4/10`, promoted in the registry to readiness Level 5 active-pilot, and given a pending v0.4.2 patch instead of being silently mutated.
- **Evidence/files consulted:** `blueprints/architect/SPEC.md`, `.claude/agents/architect.md`, `blueprints/architect/EVALS.md`, `blueprints/architect/RUN_TRACE_TEMPLATE.md`, `context/runs/`, `blueprints/agent-builder/00_playbook/frontier_agent_practices.md`, `blueprints/agent-builder/05_evals/golden_tasks/builder_golden_001_audit_architect.yaml`.
- **Open loops:** owner approval needed before applying `blueprints/agent-builder/06_patches/pending/BUILDER-PATCH-ARCH-20260615-001-v041-to-v042.md`. agent-builder needs additional pilots before moving beyond Level 5.
- **Next recommended move:** If the owner approves, apply architect v0.4.2 regression/eval cleanup.

### 2026-06-15 - agent-builder v0.3.0 frontier practice grounding added

- **Trigger:** owner asked agent-builder to use best practices, theory, playbooks, cookbooks, mental models, and terminology from OpenAI, Anthropic, Cursor, Codex, Claude Code, and other leading coding-agent builders.
- **Decision/change:** agent-builder now has a Frontier Practice Curator capability, a source-grounded frontier practices playbook, a source index, a required Frontier Practice Grounding pipeline step, a build-pack `frontier_practice_basis`, and quality-gate/eval checks against unsupported best-practice claims.
- **Open loops:** Run agent-builder's first pilot: audit architect v0.4.1 using the frontier practice basis.
- **Next recommended move:** Use agent-builder Audit Mode on architect and require the output to cite the frontier practice basis.

### 2026-06-15 - agent-builder v0.2.2 aligned to architect v0.4.1

- **Trigger:** architect moved to v0.4.1 after adding append-only handoff archives.
- **Decision/change:** agent-builder's first pilot target, registry entry, and golden eval now point to architect v0.4.1.
- **Open loops:** Run agent-builder's first pilot: audit architect v0.4.1.
- **Next recommended move:** Use agent-builder Audit Mode on architect and produce a versioned upgrade patch if needed.

### 2026-06-15 - agent-builder v0.2 initialized

- **Trigger:** owner provided agent-builder v0.2 Agent Builder Agent Spec and corrected librarian relationship.
- **Decision/change:** agent-builder is scoped as Agent Building. librarian is independent optional context, not a mandatory memory layer or dependency.
- **Open loops:** Run agent-builder's first pilot: audit architect v0.4.1.
- **Next recommended move:** Use agent-builder Audit Mode on architect and produce a versioned upgrade patch if needed.
