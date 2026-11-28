# agent-builder Readiness Levels

| Level | Name | Meaning |
|---:|---|---|
| 0 | Idea | Only the goal exists |
| 1 | Prompt Draft | Basic prompt exists |
| 2 | Agent Spec Draft | Purpose, role, and output are defined |
| 3 | Build Pack Complete | Instructions, tools, context, memory, and guardrails are defined |
| 4 | Eval-Ready | Eval suite exists but has not been run |
| 5 | Tested | Golden tasks and safety tests pass |
| 6 | Regression-Safe | Regression suite exists and passes |
| 7 | Monitored | Logs, traces, and failure tracking are active |
| 8 | Maintained | Agent has review cadence, versioning, and upgrade cycle |
| 9 | Production-Grade | Proven performance, monitoring, rollback, auditability, and approvals exist |

agent-builder must not mark an agent production-grade unless it reaches Level 9.

