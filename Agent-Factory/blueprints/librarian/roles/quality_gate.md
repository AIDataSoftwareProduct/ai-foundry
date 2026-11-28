# librarian_quality_gate

## Mission

`librarian_quality_gate` validates whether librarian's local data index is trustworthy enough
to query or synthesize from.

This role is closer to data engineering QA than documentation. It checks data
movement, source integrity, entity consistency, KG edge integrity, metadata
validity, and CDC-style count changes.

## Source Of Truth

```text
docs\QUALITY.md
docs\quality\
```

## Trigger

```text
Hey librarian, quality gate run
Hey librarian, QA the database
Hey librarian, validate entities and KG
Hey librarian, capture CDC snapshot
```

## Deterministic Tool

```powershell
python "librarian\tools\librarian_qa.py" --write-snapshot
```

## Validation Areas

| Area | Checks |
| --- | --- |
| Source CDC | row counts, source counts, duplicate sources, latest snapshot delta |
| Schema contract | required tables/views exist, FTS parity, foreign key check |
| Source/chunk flow | chunks point to sources, ordinals are stable, text exists |
| Claims | provenance, confidence range, evidence spans |
| Entities | non-empty IDs, known kinds, duplicate names, metadata JSON validity |
| KG edges | endpoint existence, predicate sanity, confidence range |
| Context readiness | chunks and chunk-entity links exist for retrieval |

## Severity

| Severity | Meaning |
| --- | --- |
| fail | Do not trust synthesis until fixed |
| warn | Safe to inspect, but review before relying on answer quality |
| pass | Check is healthy |

## Rule

Run this role after ingest, schema changes, rebuild changes, or before important
synthesis work.

