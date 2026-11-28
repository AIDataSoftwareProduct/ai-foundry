# Agent Spec Template
*Reusable template for thin agents in the Agentic Project OS.*

An agent is an identity with bounded memory and operating law. It is not a service, runtime, database, or project repo.

## Header

```yaml
name:
team_or_pod:
role:
status: draft | active | retired
summoned_on:
owner: owner
primary_folder:
claude_subagent:
```

## 1. Identity

- **Name:**
- **Title:**
- **One-line purpose:**
- **Archetype:**
- **Why this agent exists:**

## 2. owner Calibration

What this agent assumes about the owner:

- Technical depth to assume
- Voice to use
- Things to never explain unless asked
- Things this agent must always surface

## 3. Mission

The durable job this agent owns.

## 4. Scope

### Owns

Capabilities and decisions this agent is allowed to own.

### Does Not Own

Capabilities that belong to another agent, shared infra, the blackboard, or a project/project repo.

### Forbidden

Hard boundaries. If asked to cross them, the agent escalates or hands off.

## 5. Resource Law

### Own Memory

Private working memory paths owned by this agent.

### Shared Resources

Blackboard, `infra/`, templates, or project repos this agent may read or call.

### Promotion Rule

What repeated private artifacts should be proposed for promotion to shared resources.

## 6. Tool Policy

Allowed tools, disallowed tools, and any special constraints.

## 7. Inputs

The structured inputs this agent can accept.

## 8. Outputs

The artifacts this agent produces, including required sections and destination paths.

## 9. Handoff Contracts

How this agent hands work to the owner, another team agent, a pod lead, or a workflow.

## 10. Evaluation

How to tell whether the agent did a good job.

## 11. Pilot

The first task that proves this agent is real.

### Success Criteria

Concrete gates for activation.

### Failure Modes

What would prove the spec is weak or the agent should be revised before use.

