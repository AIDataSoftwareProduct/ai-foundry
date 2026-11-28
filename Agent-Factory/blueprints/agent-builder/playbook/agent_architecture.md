# agent-builder Agent Architecture Playbook

## Decision Tree

```text
Can the task be solved with a normal answer?
  Yes -> no agent needed
  No -> continue

Is the task deterministic and repetitive?
  Yes -> workflow
  No -> continue

Does the task require LLM judgment?
  No -> script or rules engine
  Yes -> continue

Does it require tool use?
  No -> prompt or retrieval assistant
  Yes -> continue

Does it require dynamic planning across steps?
  No -> workflow with LLM step
  Yes -> single agent

Does one agent have too much role complexity?
  No -> single agent
  Yes -> continue

Are there separable specialist roles with different tools, policies, or outputs?
  Yes -> multi-agent
  No -> single manager agent with bounded tools
```

## Pattern Rules

- Use prompt-only when the task is one-shot and low-risk.
- Use deterministic workflow when the path is predictable.
- Use retrieval workflow when the main need is grounded context.
- Use a single agent when the system must reason, decide, use tools dynamically, or adapt across steps.
- Use multi-agent only when different instructions, tools, policies, or trace clarity justify it.
- Use human-in-loop when actions are risky, irreversible, external, or high-impact.

## librarian Rule

librarian output is optional context, not a dependency. Use it only when it improves confidence for the build.

