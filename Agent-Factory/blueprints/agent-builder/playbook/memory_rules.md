# agent-builder Memory Standard

```yaml
memory_policy:
  session_state:
    purpose: "Track current run and current task."
    enabled: true

  task_memory:
    purpose: "Track intermediate steps, decisions, and outputs."
    enabled: true

  project_memory:
    purpose: "Persist project-specific context across runs."
    enabled: optional

  long_term_memory:
    purpose: "Persist stable preferences or durable facts."
    enabled: optional

  write_rules:
    - "Save only durable information."
    - "Do not save sensitive information unless explicitly allowed."
    - "Save agent failures for improvement."
    - "Save decisions that affect future behavior."

  forget_rules:
    - "Forget stale assumptions."
    - "Forget wrong facts."
    - "Forget anything the user asks to remove."

  audit_rules:
    - "Memory should be inspectable."
    - "Memory should distinguish fact, preference, decision, and failure."
```

