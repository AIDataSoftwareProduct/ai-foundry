# architect Versioning Protocol
*Changed equals versioned.*

architect has two histories:

1. **Spec/config history** in `CHANGELOG.md`.
2. **Run memory** in `context/memory.md`.

Git is the repository-level revert mechanism. architect's own changelog is the agent-level explanation layer: what changed, why it changed, and how to roll it back.

## Current Version

```text
0.4.1
```

## Version Rules

Use lightweight semantic versioning while architect is in pilot:

- `0.x.0` for behavior changes: role, authority, engine loops, output contract, memory model, pilot gate.
- `0.x.y` for documentation/logging corrections that do not change architect behavior.
- `1.0.0` only after architect passes its pilot and the owner accepts it as active.

## What Must Be Logged

Log every change to:

- `agent.md`
- `.claude/agents/architect.md`
- `VERSIONING.md`
- `CHANGELOG.md`
- `context/README.md`
- `context/memory.md` protocol sections
- `context/BRIEFING.md`
- `context/HANDOFF.md`
- `context/handoffs/**`
- `context/CHANGE_PROTOCOL.md`
- `context/decisions/**`
- `context/library/**`
- `context/portfolio/**`
- `EVALS.md`
- `RUN_TRACE_TEMPLATE.md`
- pilot success/failure criteria
- research/reasoning/plan loop definitions
- portfolio/run trace loop definitions
- permission/tool policy
- output contract

Do not create a new spec version for ordinary run memory entries unless the memory protocol itself changes.

## Change Entry Template

```markdown
## vX.Y.Z - YYYY-MM-DD - Short title

- **Status:** active | superseded | reverted
- **Changed files:**
- **Reason:**
- **Behavioral impact:**
- **Trace:**
- **Revert target:**
- **Notes:**
```

## Revert Model

To revert architect:

1. Identify the target version in `CHANGELOG.md`.
2. Use git to restore the files listed in that version's entry from the matching commit once committed.
3. If the target version has not yet been committed, restore manually from the changelog description and current diff.
4. Add a new changelog entry for the revert.

Until the current architect files are committed, this protocol exists but git cannot restore these files by version automatically.
