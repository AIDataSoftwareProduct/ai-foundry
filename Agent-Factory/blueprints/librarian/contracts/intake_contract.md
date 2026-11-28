# librarian Intake Contract
*Shared contract for adding processed knowledge to the blackboard.*

## Purpose

Define how the `librarian_ingestor` role and future external producers hand processed knowledge to librarian core without creating per-agent silos.

## Intake Envelope

```yaml
handoff_type: blackboard_intake
from:
to: librarian
run_id:
source:
  source_id:
  title:
  path:
  source_type:
  provenance:
processed_note:
  proposed_path:
  summary:
  domain_facets:
claims:
  - claim_id:
    claim:
    type:
    source_anchor:
    confidence:
    notes:
entities:
  - entity_id:
    name:
    kind:
    description:
    source_anchor:
edges:
  - from:
    relation:
    to:
    confidence:
open_questions:
quality_notes:
```

## Intake Rules

1. Raw sources stay in `Knowledge/Inbox/` or external source shelves until processed.
2. Processed notes belong in `Knowledge/` unless an approved migration changes this.
3. Claims must have source anchors or be rejected/flagged.
4. Unknown metadata stays metadata until repeated evidence and query need justify promotion.
5. librarian validates and indexes; it does not reinterpret the research.
6. Rebuild generated indexes only after source-of-truth files change.

## Ingest To Index Boundary

The ingest front (`librarian_ingestor`, or an external producer) owns:

- reading sources
- extracting claims
- triangulating evidence
- confidence labels
- research brief interpretation

librarian core owns:

- blackboard intake validation
- source/entity/claim/edge integrity
- indexing
- retrieval context packs
- data quality warnings

## Chronicle Boundary

The `librarian_chronicler` role records the decision/history of intake events. librarian core tracks knowledge state.

## Minimum Acceptance Criteria

An intake handoff is acceptable when:

- source is identifiable
- processed note destination is named
- claims have provenance
- entities are typed
- confidence labels exist
- open questions are explicit
- librarian can rebuild/query after intake

