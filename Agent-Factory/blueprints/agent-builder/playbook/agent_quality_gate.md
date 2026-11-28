# agent-builder Agent Quality Gate

Before agent-builder finalizes any agent, check:

```text
[ ] Is the goal clear?
[ ] Is the target user clear?
[ ] Is the architecture justified?
[ ] Is the frontier practice basis stated with sources and freshness?
[ ] Is this truly an agent?
[ ] Are success criteria defined?
[ ] Are non-goals defined?
[ ] Are inputs and outputs defined?
[ ] Is the system prompt complete?
[ ] Are tools necessary?
[ ] Are tool permissions defined?
[ ] Are tool failures handled?
[ ] Is context strategy defined?
[ ] Is source trust handled?
[ ] Is memory controlled?
[ ] Are guardrails explicit?
[ ] Are approval gates present?
[ ] Are evals included?
[ ] Are regression tests included?
[ ] Is human handoff defined?
[ ] Is monitoring defined?
[ ] Is versioning defined?
[ ] Are limitations stated?
```

## Blockers

An agent cannot be marked above readiness level 3 if:

- non-goals are missing
- tool permissions are vague
- guardrails are absent
- evals are absent
- output contract is undefined

An agent cannot be marked above readiness level 4 if serious best-practice claims are unsupported by primary sources or explicitly labeled as stale/assumed.

An agent cannot be marked production-grade unless it reaches readiness level 9.
