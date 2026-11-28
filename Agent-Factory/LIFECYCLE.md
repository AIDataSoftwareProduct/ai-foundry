# Lifecycle: how every agent is built and improved

Every change to every agent moves through one closed loop. The loop is also the **routing map**: a task is split by stage, and each stage goes to its owner with only that stage's context.

```
idea → research → framing → outcomes-plan → blueprint → execution → evaluate → learn
  ↑                                                                               │
  └──────────────────────── new ideas from feedback ──────────────────────────────┘
```

## Stages, owners, gates
| # | Stage | Question it answers | Owner | Exit gate |
|---|---|---|---|---|
| 1 | idea | What might be worth doing? | anyone (owner, eval failures, observability alerts, research) | logged as a roadmap item |
| 2 | research | What is known? Prior art, evidence | librarian | sources cited |
| 3 | framing | What exactly is the problem, for whom, and why now? | architect | **owner approves** |
| 4 | outcomes-plan | How will we know it worked? | architect | metric + target + eval tasks written **before** build |
| 5 | blueprint | What is the solution design (spec delta)? | architect | **owner approves** |
| 6 | execution | Build it | agent-builder (single writer) | tests pass |
| 7 | evaluate | Did it hit the outcome? | observability (runs the eval runner) | before/after result recorded |
| 8 | learn | What did we learn, and what's next? | observability → backlog | decision record written; new ideas logged |

Until an owning agent reaches maturity level 2 (see below), the human or the orchestrating harness performs that stage and says so in the item.

## Rules
- **The agent proposes, the owner approves.** Agents may add items at any stage and move them forward, but `framing` and `blueprint` need the owner's approval, and `done` needs eval evidence.
- **Outcomes before build.** No item enters `execution` without eval tasks that can fail.
- **Ideas need a source.** Every idea cites where it came from (eval run id, failure log, owner note, research note).
- **One writer.** Only the executing agent edits code and specs for an item. Everyone else reads and comments.
- **Kill early.** Any stage can end an item with `status: dropped` and a one-line reason.

## Maturity levels (per agent)
| Level | Name | Bar |
|---|---|---|
| 1 | blueprint | Spec exists in `blueprints/<agent>/` |
| 2 | runnable | A real subagent/skill plus a command that does its core job; a transcript or log shows it ran |
| 3 | evaluated | `agents/<agent>/evals/tasks.jsonl` plus a runner writing dated results to `evals/results/` |
| 4 | improving | At least one item went the full loop: failure → change → measured gain, with a decision record |

## Roadmap item format (`blueprints/<agent>/ROADMAP.md`)
```yaml
- id: LIB-003
  stage: outcomes-plan          # idea|research|framing|outcomes-plan|blueprint|execution|evaluate|learn|done|dropped
  source: eval LIB-EVAL-20261201 (3/10 answers missing citations)
  problem: answers drop citations when a source has no chunk ids
  outcome: ">=9/10 eval answers carry a valid citation"
  evals: agents/librarian/evals/tasks.jsonl#4,#7,#9
  gates: {framing: approved 2026-12-02, blueprint: pending}
  result: ""
```

## Roadmap review (the PM loop)
Run on request or after each eval run: read the latest `evals/results/`, failure logs and owner notes, then propose new `idea` items with sources and re-rank open items. Proposals are written to the roadmap as `stage: idea`. The owner sets priority.
