# Prompt: Evaluate architect

Use when the owner asks to evaluate architect.

```text
Evaluate architect using EVALS.md and RUN_TRACE_TEMPLATE.md.

Required:
- create or reference a run_id
- state architect version
- inspect current spec, wrapper, changelog, versioning, memory, last runs, and relevant outputs
- score each eval dimension
- identify blocker dimensions
- state whether architect remains active-pilot, promotes, or needs revision
- emit memory_update
- emit trace event block suitable for JSONL persistence
```

