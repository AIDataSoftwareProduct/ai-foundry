# librarian Quality

Date: 2026-05-14
Owner: `librarian_quality_gate`
Status: v1

## Purpose

Quality is the trust gate for librarian. It answers: can this local index be trusted
for search, graph inspection, and synthesis?

## Quality Layers

| Layer | Question |
| --- | --- |
| CDC | What changed since the last rebuild or snapshot? |
| Data contract | Do required tables, views, and generated indexes exist? |
| Source flow | Did normalized sources become chunks? |
| Entity validation | Are entities valid, typed, and metadata-safe? |
| KG validation | Do graph edges point to real nodes? |
| Claim validation | Does every claim preserve provenance and evidence? |
| Context readiness | Are chunks and entity links available for retrieval? |

## Gate Command

```powershell
python "librarian\tools\librarian_qa.py" --write-snapshot
```

## Current Policy

| Result | Action |
| --- | --- |
| Any failure | Fix before relying on synthesis |
| Warnings only | Search and inspect are allowed; note caveats |
| Clean pass | Safe for normal librarian querying |

## Snapshot Files

QA snapshots live under:

```text
docs\quality\
```

`latest_qa.json` is the current machine-readable result. Timestamped snapshots
are append-only CDC records.

## Current Result

Date: 2026-05-14

| Severity | Count |
| --- | ---: |
| fail | 0 |
| warn | 2 |
| pass | 23 |

Notes:

- QA caught invalid KG endpoint typing and a missing `rag` entity during the
  first run.
- The graph was corrected and the DB was rebuilt.
- Remaining warnings are context-link coverage issues, not blocking integrity
  failures.
