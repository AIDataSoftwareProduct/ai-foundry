Plan for LIB-003 (fixture shaped like an architect run output).

```yaml
item: LIB-003
known:
  - "LIFECYCLE.md:43 defines the roadmap item format with LIB-003 as the example"
  - "agents/librarian/AGENT.md requires a citation on every factual sentence"
inferred:
  - "missing chunk ids come from sources ingested before chunking"
missing: none
framing: "Answers drop citations when a source has no chunk ids, which breaks provenance (kernel law 2)."
options:
  - {name: backfill-chunk-ids, pros: fixes the cause, cons: touches every source, reversibility: git revert, effort: 1 day}
  - {name: cite-source-level, pros: small change, cons: coarser citations, reversibility: git revert, effort: 2 hours}
  - {name: do-nothing-yet, pros: no risk, cons: citations keep dropping, reversibility: n/a, effort: none}
choice: {option: backfill-chunk-ids, confidence: medium, why: removes the cause rather than the symptom}
outcome: ">=9/10 eval answers carry a valid citation"
evals: ["agents/librarian/evals/tasks.jsonl#4,#7,#9"]
non_goals: ["changing the ranking"]
files_to_change: ["agents/librarian/scripts/rebuild.py"]
steps:
  - {n: 1, do: add chunk ids during rebuild, depends_on: [], done_when: every chunk row has an id}
  - {n: 2, do: re-run the eval, depends_on: [1], done_when: result file written}
acceptance: [">=9/10 answers cited"]
verification: ["uv run python evals/run_evals.py"]
abort_if: ["QA check count drops"]
premortem:
  - {failure: ids change between rebuilds, early_signal: citations stop resolving after a rebuild}
  - {failure: eval tasks too easy, early_signal: baseline already passes}
next_owner: agent-builder
owner_decision_needed: "Approve framing and blueprint for LIB-003 option backfill-chunk-ids?"
```
