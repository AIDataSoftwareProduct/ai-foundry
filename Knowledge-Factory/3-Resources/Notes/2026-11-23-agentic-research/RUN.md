# Run 2026-11-23: agentic systems research + audit

**Goal:** (1) research personal agentic setups and the "factory" pattern, (2) research agent components and paradigms, (3) audit the current system brutally against (1) and (2).
**Stress test:** this also tests whether the system can decompose a task and route each piece to the right context without cross-contamination.

## Decomposition
| Track | Type | Depends on | Context given | Context withheld | Output |
|---|---|---|---|---|---|
| T1 Personal setups and factories | Web research | none | T1 brief only | Cleanup history, T2, repo internals | `T1-personal-setups-and-factories.md` |
| T2 Agent components and paradigms | Web research | none | T2 brief only | Cleanup history, T1, repo internals | `T2-agent-components-and-paradigms.md` |
| Rubric | Distillation (orchestrator) | T1, T2 | T1+T2 findings | Raw search trails | `RUBRIC.md` |
| T3 Audit | Read-only inspection + judgment | Rubric | Rubric + read access to the system | T1/T2 raw notes, orchestrator's opinions of the system | `Agentic-Project-OS/context/AUDIT-2026-11-23.md` |

## Routing rules
- T1 and T2 run in parallel as isolated subagents. Neither sees the other.
- T3 is gated on the rubric. It judges against criteria, not against the orchestrator's narrative.
- Notes follow Knowledge-Factory law: agent-written synthesis goes to `3-Resources/Notes` with sources linked; `Library` is read-only.

## Log
- Decomposition written. T1 and T2 dispatched in parallel.
- 04:07 T1 + T2 dispatched as isolated background subagents (general-purpose, web research). Orchestrator waiting; T3 gated.
- 04:11 T1 returned (note written, ~2.4k words). Waiting on T2.
- 04:12 T2 returned. Orchestrator distilled T1+T2 summaries into RUBRIC.md (22 criteria, 4 gates). T3 auditor dispatched with rubric + inspection scope only (no T1/T2 notes, no orchestrator opinions); read-only.
- 04:19 T3 returned. Orchestrator spot-verified 3 claims (Codex pipe-to-shell allow rule present; no hooks in any settings; EDGE db = 5 runs / 1 stuck 'running' / 13 calls / 0 failures, last 2026-06-17). Fixed own drift: HANDOFF commit status, index.md regenerated.

## Outcome
- Verdicts: v1 = scaffolded intent (upper); current = scaffolded intent (lower). Neither is a learning system.
- Routing self-assessment: decomposition and fan-out/fan-in worked, but were done by the orchestrator (Claude Code main session + subagents), not by the owner's system. That is rubric C22: FAIL for the system itself.
- Cost: T1 ~114k, T2 ~115k, T3 ~157k subagent tokens.
