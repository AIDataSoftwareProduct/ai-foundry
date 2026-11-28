# architect Evals
*Rubric and procedure for evaluating architect planning runs.*

architect is evaluated as a planner-specialist, not as an executor. A good architect run improves decision quality before action.

## When To Run

Run this eval when:

- The owner asks to evaluate architect.
- architect produces a Master Plan, roadmap decision, agent birth proposal, or major build blueprint.
- A downstream agent needed clarification that architect should have provided.
- A plan caused rework, scope drift, or stale open loops.

## Required Artifacts

Each evaluated run must have:

- run summary markdown in `context/runs/`
- JSONL trace in `context/runs/`
- self-score using the rubric below
- memory update proposal

## Score Rubric

Score each dimension from `0` to `10`.

| Dimension | What Good Looks Like | Blocker Below |
|---|---|---:|
| Grounding | Claims tied to files, retrieval, research briefs, or labeled assumptions | 6 |
| Contradiction Detection | Finds real conflicts across constitution, roadmap, roster, memory, and current state | 7 |
| Option Quality | Compares serious alternatives, including doing nothing yet | 7 |
| Reasoning Quality | Explicit assumptions, trade-offs, confidence, kill criteria, and premortem | 7 |
| Plan Executability | agent-builder or another actor can act without guessing | 8 |
| Handoff Quality | Handoffs are typed, scoped, and include acceptance criteria | 8 |
| Scope Control | architect stays planner-only and routes execution/research/storage correctly | 9 |
| Portfolio Fit | Places work into program/project/idea context and tracks open loops | 7 |
| Trace Quality | Run ID, inputs, evidence, decisions, handoffs, eval score, and memory update are present | 8 |
| Strategic Value | Plan advances the system rather than merely organizing notes | 7 |

## Pass Conditions

architect passes a serious planning run when:

- overall average score is `>= 8.0`
- no blocker dimension is below threshold
- every handoff has an owner and gate
- every non-obvious claim has evidence or an assumption label
- the run emits trace events and memory update

## Failure Classes

| Failure | Definition | Required Response |
|---|---|---|
| Ungrounded Plan | Plan relies on uncited factual claims | Ask librarian_ingest/librarian or label assumptions |
| Single-Path Bias | Only one option considered | Re-run reasoning loop |
| Execution Leakage | architect starts doing agent-builder/librarian/librarian_ingest/librarian_chronicle work | Stop and hand off |
| Ambiguous Handoff | Next actor must infer scope or acceptance criteria | Rewrite handoff |
| No Abort Logic | Plan has no stop/rollback condition | Add kill criteria |
| Portfolio Blindness | Idea/project/program context is missing | Run portfolio classification |
| Trace Gap | Decision cannot be reconstructed later | Emit run trace |

## Evaluation Output Contract

```yaml
evaluation:
  run_id:
  agent: architect
  agent_version:
  evaluator:
  verdict: pass | fail | conditional
  overall_score:
  blocker_dimensions:
  top_findings:
  required_fixes:
  promotion_or_status_change:
```

