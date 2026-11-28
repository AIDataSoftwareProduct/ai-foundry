# fixture roadmap (LIFECYCLE.md example plus an idea and a done item)

```yaml
- id: LIB-003
  stage: outcomes-plan
  source: eval LIB-EVAL-20261201 (3/10 answers missing citations)
  problem: answers drop citations when a source has no chunk ids
  outcome: ">=9/10 eval answers carry a valid citation"
  evals: agents/librarian/evals/tasks.jsonl#4,#7,#9
  gates: {framing: approved 2026-12-02, blueprint: pending}
  result: ""

- id: OBS-009
  stage: idea
  source: owner note 2026-11-25
  problem: no cross-agent view of runs
  outcome: ""
  evals: ""
  gates: {}
  result: ""

- id: OBS-010
  stage: done
  source: audit 2026-11-23
  problem: runs lose status on crash
  outcome: "6/6 termination tests pass"
  evals: tests/test_run_termination.py
  gates:
    r1: {framing: "approved 2026-11-20", blueprint: "rejected 2026-11-21"}
    r2: {framing: "approved 2026-11-23 (owner, 'Approve r2')", blueprint: "approved 2026-11-23"}
  result: "red 5/6 -> green 6/6"
```
