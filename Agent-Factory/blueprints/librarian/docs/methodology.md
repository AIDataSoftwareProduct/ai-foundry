# librarian Methodology

librarian is a local-first knowledge indexing workflow. The public repo should define
the method, schema, and code. The personal corpus and generated database should
stay local.

## Principles

- Keep raw personal material out of Git.
- Treat markdown tables and normalized source files as local source of truth.
- Treat SQLite as a generated index that can be deleted and rebuilt.
- Preserve provenance for every extracted claim.
- Prefer small, inspectable schemas over heavyweight ontology work.
- Add automation only after the manual workflow is clear.

## Local Workflow

```text
Ingest -> Normalize -> Extract -> Structure -> Retrieve -> Synthesize -> Improve
```

1. Ingest: collect local documents in a private folder.
2. Normalize: convert useful sources into clean markdown under `data/normalized/`.
3. Extract: record claims, entities, and relationships in local markdown tables.
4. Structure: rebuild `data/knowledge.db` using `scripts/rebuild_dex.py`.
5. Retrieve: use SQL and FTS5 over the generated database.
6. Synthesize: write conclusions separately from the raw corpus.
7. Improve: update the schema or method when repeated friction appears.

## Local Data Layout

```text
data/
  normalized/
    <source-id>.md
  claims.md
  entities.md
  edges.md
  knowledge.db
```

`data/` is ignored by Git. The files below describe the expected shape.

## Normalized Sources

Each source is a markdown file with frontmatter:

```markdown
---
source_id: source-a
title: "Readable Source Title"
file_path: "local/path/to/original"
file_type: markdown
parsing_status: ok
parsing_notes: ""
topics: [topic-a, topic-b]
duplicate_aliases:
  - "local/path/to/duplicate.pdf"
---

# Source Title

## Section
Normalized source text.
```

## claims.md

```markdown
| claim_id | text | kind | source_id | chunk_id | evidence_span | confidence | extractor |
|---|---|---|---|---|---|---|---|
| c-0001 | Plain-English claim. | fact | source-a | source-a#0 | Short source quote. | 0.9 | manual |
```

Claim kinds should be small and consistent: `fact`, `recommendation`,
`opinion`, `warning`, or `question`.

## entities.md

```markdown
| entity_id | name | kind | one_liner | canonical_url | metadata |
|---|---|---|---|---|---|
| sqlite | SQLite | tool | Embedded relational database. | https://sqlite.org/ |  |
| gpt-3 | GPT-3 | model | 2020 autoregressive model; params: 175B | https://arxiv.org/abs/2005.14165 | {"year":"2020","parameters":"175B","model_type_objective":"autoregressive"} |
```

Entity kinds should stay simple: `tool`, `concept`, `framework`, `company`,
`person`, `paper`, or `model`.

Use `metadata` JSON for type-specific attributes that should remain queryable.
For model catalog rows, keep fields such as `year`, `paper`,
`model_type_objective`, `parameters`, and `training_corpora` in metadata instead
of flattening everything into `one_liner`.

The rebuild script also supports wide entity tables. Known columns
(`entity_id`, `name`, `kind`, `one_liner`, `canonical_url`, `metadata`) map to
the relational entity schema. Any additional non-empty columns are automatically
preserved as JSON metadata keys. Explicit `metadata` JSON wins when it contains
the same key.

## edges.md

```markdown
| subject_kind | subject_id | predicate | object_kind | object_id | confidence | notes |
|---|---|---|---|---|---|---|
| claim | c-0001 | SUPPORTS | entity | sqlite | 0.8 | Optional note. |
```

Recommended predicates:

- `SUPPORTS`
- `CONTRADICTS`
- `RELATED_TO`
- `PART_OF`
- `USED_FOR`
- `ASKS`
- `DERIVED_FROM`

`MENTIONS` edges are auto-derived by the rebuild script from chunk text and
entity names.

## Publishing Rules

Commit:

- methodology
- schema
- scripts
- small synthetic examples, if needed later
- CI/config files

Do not commit:

- `data/`
- `knowledge.db`
- `.env`
- raw PDFs, private documents, screenshots, or personal files
- virtual environments
- local editor or assistant state
