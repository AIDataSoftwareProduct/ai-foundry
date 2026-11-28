# Workflows

Workflows are **compositions, not capabilities**. Each workflow is a repeatable recipe that calls roster agents (see `ROSTER.md`, rule 6) in a defined sequence, with a trigger, handoffs, and a defined output artifact.

## Anatomy of a workflow

```yaml
name: jd-analyzer-weekly        # what it's called
trigger: weekly | on-demand | on-event (e.g. new file in Inbox)
calls:                          # roster agents it composes, in order
  - Meta/Research: gather new JDs in target roles
  - BA/Requirements: extract skills and requirement patterns
  - PM/Market: position my profile against the patterns
  - Strategy: the "so what" — what to learn, claim, or build next
output: artifact in Knowledge/Templates format, filed in the vault
state: where intermediate handoffs live (blackboard path, not chat)
```

## Rules

1. A workflow never contains domain knowledge — it borrows it from agents. If a workflow "knows" something, that knowledge belongs in a pod (or the Knowledge Library) and the workflow should reference it.
2. Workflows write their outputs to the blackboard with provenance, like everything else.
3. A workflow that keeps accumulating its own unique expertise is a promotion candidate → Agent Smith drafts a sub-agent spec from it.
4. Implemented workflows (LangGraph, scripts, Claude Code skills) live in subfolders here; this README is the registry.

## Registry

| Workflow | Trigger | Status |
|---|---|---|
| LangGraph/council_of_llms.py | on-demand | seed/experiment, not wired |
| OS change continuity | after significant OS changes | active protocol in `context/CHANGE_PROTOCOL.md` |
| *(inbox-processing, weekly digest, JD analyzer — planned, see ROADMAP)* | | |
