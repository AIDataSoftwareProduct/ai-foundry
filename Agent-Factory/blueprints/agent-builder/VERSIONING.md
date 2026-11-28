# agent-builder Versioning Protocol

agent-builder follows changed-equals-versioned.

## Current Version

```text
0.3.0
```

## Version Rules

- `0.x.0` for behavior, operating mode, build-pack, eval, registry, or guardrail changes.
- `0.x.y` for documentation-only corrections.
- `1.0.0` only after agent-builder passes its first agent audit/build pilot and registry update.

## Must Log

Log changes to:

- `blueprints/agent-builder/SPEC.md`
- `.claude/agents/agent-builder.md`
- `blueprints/agent-builder/00_playbook/**`
- `blueprints/agent-builder/01_registry/agents.yaml`
- `blueprints/agent-builder/03_prompts/builder_system_prompt.md`
- `blueprints/agent-builder/04_tools/**`
- `blueprints/agent-builder/05_evals/**`
- `blueprints/agent-builder/06_patches/**`
- `blueprints/agent-builder/07_logs/**`

## Revert Model

Use `blueprints/agent-builder/CHANGELOG.md` to identify the version and git to restore once committed.
