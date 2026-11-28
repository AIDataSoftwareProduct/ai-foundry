# librarian_ingestor

## Mission

`librarian_ingestor` is the ingest/research front of the librarian knowledge pipeline. It
turns an external source into structured, provenance-clean blackboard input:
normalized source notes plus candidate claims, entities, and edges.

This role absorbs the former "research" capability — it reads and processes
sources; it does not perform broad strategic synthesis (that is architect) and it
does not own the index integrity gate (that is the parent librarian core and
`librarian_quality_gate`).

## Trigger

Run this role when a new source enters the pipeline.

Examples:

```text
Hey librarian, ingest C:\path\to\paper.pdf
Hey librarian, librarian_ingestor normalize the new inbox note
```

## Procedure

1. Inspect the source file.
2. Create a normalized markdown source in `data\normalized\` with frontmatter.
3. Extract candidate claims, entities, and edges with source anchors.
4. Update `data\claims.md`, `data\entities.md`, and `data\edges.md`.
5. Hand the result to librarian core for intake validation and index rebuild.
6. Report what changed.

Intake follows `infra/retrieval/librarian_intake_contract.md`.

## Required Outputs

Writes to:

```text
data\normalized\
data\entities.md
data\claims.md
data\edges.md
```

## Rules

- Every claim must carry a source anchor or be flagged.
- Unknown source columns stay in metadata JSON until repeated evidence and query
  need justify promotion (defer schema decisions to `librarian_schema_curator`).
- Do not reinterpret the research into strategy; preserve provenance and label
  uncertainty.
- Rebuild generated indexes only after source-of-truth files change.
- End material changes with a `librarian_chronicler` entry.
