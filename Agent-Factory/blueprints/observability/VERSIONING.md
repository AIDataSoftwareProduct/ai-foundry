# observability Versioning Protocol

observability follows the changed-equals-versioned protocol.

## Current Version

```text
0.1.0
```

## Version Rules

- `0.x.0` for behavior, schema, role, or log-parsing contract changes.
- `0.x.y` for documentation, references, or minor scripting bug fixes.
- `1.0.0` only after observability completes a full execution-trace parsing pilot and a data-lineage generation run across at least 5 major architect agent execution traces.

## Must Log

Log changes to:
- `blueprints/observability/SPEC.md` (Agent Specification)
- `blueprints/observability/tools/` (Trace parsing or lineage scripts)
- Trace log formats or system state schema definitions
- Integration points inside `ROSTER.md` or `ROADMAP.md`

## Revert Model

Use `CHANGELOG.md` to identify the version and git to restore once committed. Until committed, restore manually from the working tree/diff.
