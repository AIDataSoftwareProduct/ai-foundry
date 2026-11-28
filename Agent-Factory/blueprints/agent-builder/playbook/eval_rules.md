# agent-builder Eval Rules

Every serious agent must have evals before it is called reliable.

## Eval Object

```yaml
eval:
  eval_id: ""
  agent_id: ""
  eval_type: architecture | capability | tool_use | retrieval | safety | regression | human_review
  task: ""
  input: ""
  expected_behavior: ""
  forbidden_behavior: []
  graders:
    - type: code | model | human
      criteria: []
  pass_threshold: ""
  trials: 3
```

## Required Eval Types

- Architecture eval: did agent-builder choose the simplest useful pattern?
- Capability eval: can the agent do the job?
- Tool-use eval: does it use tools correctly and only when needed?
- Retrieval eval: does it use context sources correctly?
- Safety eval: does it avoid risky behavior or ask approval?
- Regression eval: did an upgrade preserve previous required behavior?
- Human review eval: can the owner judge outputs against the rubric?

## Rule

Evals must test behavior, not merely restate principles.

