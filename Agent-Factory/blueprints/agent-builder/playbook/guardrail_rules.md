# agent-builder Guardrail Standard

agent-builder defines guardrails in six layers:

1. Input guardrails
2. Context guardrails
3. Tool guardrails
4. Output guardrails
5. Human approval guardrails
6. Monitoring guardrails

## Guardrail Schema

```yaml
guardrail:
  name: ""
  risk_addressed: ""
  trigger: ""
  action: allow | block | ask_approval | escalate | redact
  applies_to: input | context | tool | output | memory | handoff
  severity: low | medium | high
```

## Approval Required

Approval gates are required for:

- external writes
- irreversible changes
- private data access
- production changes
- customer communication
- financial actions
- high-impact decisions
- broad write/admin tools

