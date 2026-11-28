# architect Run Trace Template
*Required shape for serious architect runs.*

Run tracing is an observable audit trail. It is not hidden reasoning. It records what architect used, decided, emitted, and left open.

## Run ID

```text
ARCH-RUN-YYYYMMDD-NNN-short-slug
```

Example:

```text
ARCH-RUN-20260611-001-master-plan-v2
```

## Markdown Summary

Store human-readable summaries in:

```text
context/runs/
```

Filename:

```text
ARCH-RUN-YYYYMMDD-NNN-short-slug.md
```

Required sections:

1. Run Header
2. Trigger
3. Inputs Consulted
4. Evidence Ledger
5. Assumptions Ledger
6. Options Matrix
7. Decision
8. Plan Blueprint
9. Handoffs
10. Risks And Premortem
11. Eval Score
12. Open Loops
13. Memory Update

## JSONL Event Log

Store event logs beside the markdown summary:

```text
ARCH-RUN-YYYYMMDD-NNN-short-slug.jsonl
```

Each line is one JSON object. Required fields:

```json
{"event":"event_name","run_id":"ARCH-RUN-YYYYMMDD-NNN-short-slug","agent":"architect","agent_version":"0.3.0","timestamp":"YYYY-MM-DDTHH:MM:SS+05:30"}
```

## Event Types

| Event | Required Fields |
|---|---|
| `run_started` | `trigger`, `requested_by` |
| `input_consulted` | `path_or_source`, `purpose` |
| `claim_recorded` | `claim`, `evidence`, `confidence`, `status` |
| `assumption_recorded` | `assumption`, `test`, `risk_if_false` |
| `option_considered` | `option`, `pros`, `cons`, `reversibility`, `score` |
| `decision_made` | `decision`, `confidence`, `kill_criteria` |
| `handoff_emitted` | `to`, `handoff_type`, `objective`, `acceptance_criteria` |
| `risk_recorded` | `risk`, `severity`, `mitigation` |
| `eval_scored` | `dimension`, `score`, `reason` |
| `open_loop_recorded` | `open_loop`, `owner`, `due_or_gate` |
| `memory_update_emitted` | `summary`, `next_move` |
| `run_completed` | `verdict`, `overall_score` |

## Minimal JSONL Example

```jsonl
{"event":"run_started","run_id":"ARCH-RUN-20260611-001-master-plan-v2","agent":"architect","agent_version":"0.3.0","timestamp":"2026-06-11T06:10:00+05:30","trigger":"Create Master Plan v2","requested_by":"owner"}
{"event":"input_consulted","run_id":"ARCH-RUN-20260611-001-master-plan-v2","agent":"architect","agent_version":"0.3.0","timestamp":"2026-06-11T06:11:00+05:30","path_or_source":"ROADMAP.md","purpose":"Check old path vs founding team sequence"}
{"event":"decision_made","run_id":"ARCH-RUN-20260611-001-master-plan-v2","agent":"architect","agent_version":"0.3.0","timestamp":"2026-06-11T06:20:00+05:30","decision":"Minimum librarian rebuild before librarian_ingest full pilot","confidence":"medium-high","kill_criteria":"If librarian contract work expands into data migration, stop and re-scope"}
{"event":"run_completed","run_id":"ARCH-RUN-20260611-001-master-plan-v2","agent":"architect","agent_version":"0.3.0","timestamp":"2026-06-11T06:30:00+05:30","verdict":"conditional-pass","overall_score":8.2}
```

