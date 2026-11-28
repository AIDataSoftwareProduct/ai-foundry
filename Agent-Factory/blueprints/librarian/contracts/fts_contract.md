# librarian FTS Retrieval Contract
*Shared contract for asking librarian what the system knows.*

## Purpose

Provide one retrieval interface for architect, agent-builder, and future agents.

librarian retrieval is optional context. A consuming agent requests librarian only when the result is relevant, likely to improve confidence, acceptable in cost/latency, and allowed by guardrails.

## Request Envelope

```yaml
handoff_type: retrieval_request
to: librarian
from:
run_id:
query:
purpose:
scope:
  include_sources:
  include_claims:
  include_entities:
  include_edges:
  include_chunks:
filters:
  source_ids:
  domains:
  item_types:
  date_range:
expected_output: context_pack | table | entity_brief | qa_report
max_results:
confidence_required:
```

## Response Envelope

```yaml
handoff_type: retrieval_context_pack
from: librarian
to:
run_id:
query:
scope:
sources:
claims:
entities:
edges:
chunks:
data_quality_notes:
limitations:
recommended_next_owner:
```

## Required Response Rules

- Every retrieved claim must include source/provenance when available.
- librarian must distinguish exact retrieval from synthesis.
- librarian must name empty or weak results.
- librarian must report stale/missing index concerns.
- librarian must not convert retrieval results into broad strategy; that belongs to architect.

## Current Operational Commands

From vault root:

```powershell
python "librarian\tools\librarian_local.py" summary
python "librarian\tools\librarian_local.py" entities
python "librarian\tools\librarian_local.py" search "query"
```

QA:

```powershell
python "librarian\tools\librarian_qa.py" --write-snapshot
```

Rebuild generated projection after approved source changes:

```powershell
python "librarian\repo\scripts\rebuild_dex.py" --data-dir "librarian\data"
```

If the public librarian rebuild script is unavailable in this vault, librarian repairs its own implementation path before any rebuild-dependent pilot (librarian owns its own pipeline code).

## Quality Gate

A retrieval context pack passes when:

- query and purpose are recorded
- source paths or IDs are named
- claims/entities are separable
- limitations are explicit
- next owner is named
