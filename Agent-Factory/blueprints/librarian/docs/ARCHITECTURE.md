# librarian Architecture

Date: 2026-05-14
Status: v1 local architecture

## Shape

librarian is a local-first knowledge system controlled from Codex chat.

The public GitHub repo contains reusable method, schema, and code. The local
workspace contains private data, raw files, generated SQLite databases, and
operator notes.

## Runtime Flow

```text
User command
-> librarian core (interprets request, routes)
-> optional sub-agent role
-> local markdown source of truth
-> SQLite rebuild
-> query or synthesis answer
-> librarian_chronicler update
```

## Storage

| Layer | Purpose | Source of truth |
| --- | --- | --- |
| Markdown normalized sources | Human-readable source records | Yes |
| Markdown tables | Entities, claims, edges | Yes |
| SQLite | Rebuilt query index | No |
| FTS tables | Search over source chunks | No |
| JSON metadata | Flexible evolving attributes | Yes, inside markdown tables |
| Vectors | Not implemented yet | No |

## Agent Roles

Request interpretation and routing are done by librarian core (the parent agent), not
a separate role.

| Agent | Responsibility |
| --- | --- |
| `librarian_ingestor` | Convert external sources into normalized markdown and table rows (ingest/research front). |
| `librarian_schema_curator` | Curate whether metadata should remain flexible JSON or become schema (librarian-pipeline scope only). |
| `librarian_stack_keeper` | Maintain runtime, storage, dependency, and migration decisions. |
| `librarian_board_librarian` | Track external visual boards and whiteboard URLs. |
| `librarian_quality_gate` | Validate source flow, entity quality, KG integrity, and CDC snapshots. |
| `librarian_eval_runner` | Evaluate retrieval context and synthesis grounding. |
| `librarian_chronicler` | Maintain structured project memory and architecture history. |

## Current Data Rule

Known fields land in stable schema columns. Unknown columnar evidence is not
discarded; it is preserved in metadata JSON for later review.

## Self-Learning Loop

librarian learns schema pressure from repeated source evidence:

```text
new source table
-> known fields map into stable entity columns
-> unknown fields map into metadata JSON
-> schema curator reviews repeated keys
-> useful stable keys get proposed for views or columns
-> chronicler records the decision and verification
```

Current evidence sources for model metadata:

| Source | Evidence type |
| --- | --- |
| `<model-catalog source>` | year, paper, objective, short info, parameters, training corpora |
| `<open-model-list source>` | release date, checkpoints, paper/blog, parameters, context length, license, try-it links, datasets |

## Supporting Registries

| Registry | Owner | Purpose |
| --- | --- | --- |
| `docs\STACK.md` | `librarian_stack_keeper` | Current stack, candidate dependencies, migration triggers, rollback notes |
| `docs\BOARDS.md` | `librarian_board_librarian` | Excalidraw, tldraw, and other external visual workspace URLs |
| `docs\QUALITY.md` | `librarian_quality_gate` | QA policy, data validation layers, snapshot location |
| `docs\EVALS.md` | `librarian_eval_runner` | Retrieval and synthesis test cases |
