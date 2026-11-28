# librarian Versioning Protocol

librarian follows changed-equals-versioned.

## Current Version

```text
0.2.1
```

## Version Rules

- `0.x.0` for behavior/contract changes.
- `0.x.y` for documentation clarifications.
- `1.0.0` only after librarian passes a full retrieval/intake pilot with current architect/agent-builder/agent consumers.

## Must Log

Log changes to:

- `blueprints/librarian/SPEC.md`
- `.claude/agents/librarian.md`
- `infra/retrieval/librarian_fts_contract.md`
- `infra/retrieval/librarian_intake_contract.md`
- librarian pilot criteria
- librarian tool policy
- source-of-truth/index ownership rules

## Revert Model

Use `CHANGELOG.md` to identify the version and git to restore once committed. Until committed, restore manually from the working tree/diff.

