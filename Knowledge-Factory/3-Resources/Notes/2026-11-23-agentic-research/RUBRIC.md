# Audit Rubric: real agentic system vs. prompt theatre

*Distilled by the orchestrator from T1 (personal setups and factories) and T2 (components and paradigms), 2026-11-23. Sources are in those notes. Score each criterion **PASS / PARTIAL / FAIL / N/A** with file or log evidence. No evidence means FAIL.*

## A. Is it an agent at all? (gate criteria; failing all four = prompt theatre)
1. **Something executes.** There's a runnable command or entry point and logs or outputs from real runs, not only `.md` files.
2. **Tools are real.** Transcripts or logs show tool calls with arguments and results, not tools described in prose.
3. **An eval set exists.** A versioned task/question file plus a script or procedure that runs it.
4. **The feedback loop changed behaviour.** A failure is linked to a change (prompt/skill/tool), followed by a measured improvement.

## B. Components
5. **Loop control.** Stopping criteria exist (max turns, budget, verification), and runs end on "verified done".
6. **Eval results are recorded.** Dated runs, compared before and after changes. An LLM judge, if used, has pass/fail rubrics checked against human labels.
7. **Memory is written and read.** Runs write memory that later runs read, and behaviour depends on a stored item.
8. **Memory hygiene.** A pruning or merging policy exists and has actually been executed (not append-only).
9. **Context budget.** The token footprint is known. Always-loaded instruction files are small (≤~60 lines) or tested for effect, because always-loaded persona or rule files can lower success and add >20% cost.
10. **Progressive disclosure.** Detail lives in skills or docs that load only when relevant, not in the system prompt.
11. **Guardrails enforced in code.** Hooks, sandbox, permission modes, with a deny log or a test, not "NEVER" in a prompt. The lethal trifecta (private data + untrusted input + a way to send data out) is addressed.
12. **Human gates on irreversible actions.** There's evidence of pause and approval.
13. **Observability.** Past runs can be inspected (calls, tokens, cost).
14. **Multi-agent is justified.** Subagents have distinct tools or context and a known cost. One writer, many readers. No persona role-play.
15. **Regression on upgrades.** Model or harness changes are tested against the eval set.

## C. Knowledge-factory fitness (personal setup)
16. **Raw vs. synthesized separation.** Immutable sources plus an agent-maintained synthesis layer, with provenance links.
17. **Ingest → query → lint operations** exist as repeatable procedures (skills or scripts) and have been run.
18. **Index and log.** There's an index for navigation and an append-only log of operations.
19. **Retrieval fit.** grep/agentic search first. Vectors or graphs are added only when evals show failures. No stale indexes.
20. **Decisions captured.** ADR-style decision records are linked to the work they affected.
21. **Factory blueprint.** Human-owned spec → stages with fresh context and state in files/git → automated pass/fail checks → human final acceptance.
22. **Decomposition and routing.** The system itself (not a human or orchestrator in chat) can split a task, route each part to an isolated context, and fan the results back in.

## Verdict scale
- **Prompt theatre:** gate criteria A1–A4 all FAIL.
- **Scaffolded intent:** structure and rules exist, but few things execute and nothing is measured.
- **Working agent system:** A1–A3 pass, plus most of B.
- **Learning agent system:** A4 passes, with a recorded eval-driven change in behaviour.
