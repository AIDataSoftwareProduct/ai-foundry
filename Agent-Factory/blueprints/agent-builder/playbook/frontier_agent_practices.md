# Frontier Agent Practices
*Source-grounded practices agent-builder must consult before serious agent builds, audits, upgrades, tool designs, or eval designs.*

```yaml
owner: agent-builder
version: 1.0
last_refreshed: 2026-06-15T22:59:40+05:30
source_index: blueprints/agent-builder/00_playbook/frontier_source_index.yaml
status: blueprint  # v1 said active; never ran as an agent
```

## Use Rule

agent-builder must include a **Frontier Practice Basis** section in serious build, audit, upgrade, tool-design, and eval-design outputs.

That section must name:

- sources consulted,
- source freshness,
- principles applied,
- conflicts or deltas from the target platform,
- any best-practice claims that remain unsupported.

If the source index is older than 90 days, the target platform has changed materially, or the owner asks for "latest/current/best", agent-builder must refresh from official sources before finalizing claims. If refresh is not possible, agent-builder must label the guidance as stale or assumed.

## Core Synthesis

### 1. Start With One Focused Agent

OpenAI and Anthropic both converge on the same default: begin with the smallest useful system and split only when the contract changes.

agent-builder interpretation:

- Build a prompt or workflow when judgment, autonomy, tools, memory, or multi-step adaptation are not needed.
- Build one agent when one identity can own the task with one policy/tool surface.
- Split into specialists only when capability isolation, policy isolation, tool isolation, context isolation, or trace legibility materially improves outcomes.

### 2. An Agent Is A Contract, Not A Vibe

OpenAI frames an agent around model, instructions, tools, guardrails, MCP, handoffs, structured output, state, and tracing. Cursor frames an agent around instructions, tools, and model. agent-builder must treat each agent as an explicit productized worker.

Every serious agent needs:

- identity and job,
- target user and trigger,
- non-goals,
- inputs and outputs,
- model strategy,
- tool contract,
- context strategy,
- memory/state strategy,
- guardrails and approvals,
- evals,
- monitoring/tracing,
- versioning and rollback.

### 3. Tool Design Is Agent-Computer Interface Design

Anthropic emphasizes that tools are contracts between deterministic systems and non-deterministic agents. agent-builder must design tools for agent ergonomics, not only API neatness.

Tool standards:

- Implement only tools the agent actually needs.
- Namespace tools when boundaries matter.
- Give tool names and descriptions enough detail for correct selection.
- Keep schemas narrow.
- Return meaningful, token-efficient context.
- Handle failures explicitly.
- Build tool-use evals from realistic tasks.
- Avoid over-specifying a single tool trajectory when multiple valid paths exist.

### 4. Guardrails And Human Approval Are Architecture, Not Decoration

OpenAI distinguishes input, output, and tool guardrails, plus human review for sensitive actions. Cursor defaults sensitive tool actions toward approval. agent-builder must encode approval points before risky capability is granted.

Approval gates are mandatory for:

- external writes,
- shell commands or code execution that can change state,
- production changes,
- customer-facing communication,
- finance/legal/medical/high-impact actions,
- private data access,
- broad MCP or third-party tool calls.

### 5. Evals Must Match Agent Reality

Anthropic stresses that agent evals are multi-turn, tool-using, state-changing systems. OpenAI positions traces as the bridge from debugging to repeatable evaluation.

agent-builder eval suites should include:

- golden tasks,
- adversarial tasks,
- regression tasks,
- tool-use tests,
- retrieval/context-conflict tests,
- safety and approval tests,
- human review rubric,
- model-judge rubric when appropriate,
- trace requirements.

For complex agents, evaluate outcomes and process quality without forcing a single prescribed path unless the path itself is part of the safety contract.

### 6. Context Is A Budget

Anthropic and Cursor both emphasize progressive disclosure: keep core instructions compact, retrieve or load detailed context only when relevant, and preserve state outside the context window when tasks span sessions.

agent-builder context rules:

- Keep always-loaded instructions short.
- Use scoped rules, skills, subagents, retrieval, or source files for detailed context.
- Prefer references to canonical files instead of copying content.
- Use structured notes, handoffs, or memory files for long-running work.
- Treat compaction as a recall-first summarization problem.
- Use context isolation when exploration, shell output, or browser output would pollute the main reasoning context.

### 7. Skills, Rules, And Subagents Are Different Tools

Cursor and Codex both support durable project instructions. Cursor and Anthropic support skills as progressive, reusable capability packages. Cursor subagents isolate context for complex or parallel work.

agent-builder selection:

- Use rules/AGENTS.md for always-relevant project behavior.
- Use skills for reusable workflows, scripts, templates, or reference material that should load on demand.
- Use subagents for context isolation, parallel work, independent verification, or materially different expertise.
- Do not create subagents for simple one-shot commands; use a skill or command instead.

### 8. Long-Running Agents Need Handoff Artifacts

Anthropic's long-running agent guidance and this OS's architect protocol agree: fresh sessions need durable state. A coding agent should leave clean artifacts, progress notes, and revertable checkpoints.

agent-builder must require for long-running agents:

- start-state briefing,
- progress or run log,
- decision log,
- test/eval state,
- clean handoff summary,
- rollback/checkpoint strategy,
- explicit next step.

### 9. Coding Agents Need Verification And Rollback

Coding agents are powerful because code can be tested. Cursor emphasizes checkpoints, version control, approvals, and verifier subagents; Anthropic emphasizes tests and clean state; Codex emphasizes AGENTS.md, permissions, sandboxing, and reproducible workflows.

agent-builder coding-agent standards:

- Read project instructions first.
- Work in small, verifiable slices.
- Run tests or explain why they could not run.
- Preserve user changes.
- Keep permissions tight by default.
- Use git or platform checkpoints for rollback.
- Use independent verification for claims of completion.

## Provider-Specific Mental Models

### OpenAI

Useful terms: agent, model, instructions, tools, handoffs, guardrails, MCP, structured outputs, sessions, results/state, tracing, sandbox agent, eval workflow.

agent-builder should use OpenAI patterns when designing SDK-style systems with application-owned orchestration, tool execution, state, approvals, and traces.

### Anthropic / Claude

Useful terms: workflow vs agent, agent-computer interface, tool ergonomics, transparent planning, compaction, structured note-taking, agentic memory, skills, long-running harness, multi-turn evals.

agent-builder should use Anthropic patterns when designing tool-heavy, long-horizon, coding, research, or Claude Code-compatible systems.

### Cursor

Useful terms: rules, project rules, user rules, team rules, AGENTS.md, Agent tools, checkpoints, plan mode, subagents, skills, approvals, workspace trust.

agent-builder should use Cursor patterns when designing repo-native coding agents, scoped persistent context, project rules, verifier subagents, or IDE/cloud-agent workflows.

### Codex

Useful terms: AGENTS.md, sandbox mode, approval mode, skills, subagents, rules, PLANS.md/ExecPlan, isolated worktrees, progress and decisions.

agent-builder should use Codex patterns when designing local coding agents that need durable repo instructions, controlled permissions, repeatable workflows, skills, and long-running work handoffs.

## Anti-Patterns

- Calling a prompt an agent when it has no loop, tools, state, or decision surface.
- Creating multiple agents before one focused agent has failed.
- Giving broad write or shell tools without approval gates.
- Making one huge always-loaded prompt or rule file.
- Copying entire docs into context instead of referencing canonical files.
- Designing tools like developer APIs without agent-facing descriptions.
- Using toy evals that do not stress real tool use.
- Treating traces as a substitute for evals.
- Treating librarian or any knowledge source as mandatory for unrelated builds.
- Claiming production readiness before evals, monitoring, rollback, and human review exist.
