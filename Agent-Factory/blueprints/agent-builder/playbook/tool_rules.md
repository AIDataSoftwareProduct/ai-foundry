# agent-builder Tool Design Standard

Every tool must have:

```yaml
tool:
  name: ""
  namespace: ""
  purpose: ""
  user_value: ""
  when_to_use: []
  when_not_to_use: []
  input_schema: {}
  output_schema: {}
  examples: []
  permission_level: read | write | execute | admin
  approval_required: true
  rate_limits: ""
  failure_modes: []
  retry_policy: ""
  fallback_behavior: ""
  logging: []
  security_notes: []
```

Rules:

- Tool names must be clear.
- Tool descriptions must tell the agent when to use the tool.
- Tool outputs must return useful context, not raw noise.
- Tool schemas must be narrow.
- Write tools need approval gates.
- Dangerous tools need blocking rules.
- Tools must be tested with tool-use evals.

