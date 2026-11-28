# architect Context Library

Private operating library for architect.

This library contains reusable prompts, frameworks, templates, and rubrics that improve architect's planning quality. It is private to architect unless a component proves useful to other agents, in which case architect should propose promotion to shared blackboard/workflow space.

## Structure

```text
prompts/      reusable invocation prompts
frameworks/   decision and analysis frames
templates/    required output shapes
rubrics/      scoring rubrics
```

## Promotion Rule

Promote a private library asset when:

- a second team agent needs it
- it becomes part of a shared workflow
- it defines a cross-agent contract
- it is used successfully in at least three runs

