# librarian Internal Agents

librarian is operated as a local agent/sub-agent architecture. These files define the
roles used by the Codex session when the user says `Hey librarian`.

The roles are lightweight operating contracts, not separate services yet.

## Current Roles

Request interpretation and routing are done by the parent librarian agent, not a
separate role. The roles below are operating modes it dispatches to.

| Agent | Purpose | Writes |
| --- | --- | --- |
| `librarian_ingestor` | Ingest/research front: normalizes sources, extracts claims/entities/edges, updates markdown sources of truth. | `data\normalized\`, `data\entities.md`, `data\claims.md`, `data\edges.md` |
| `librarian_schema_curator` | Curates librarian-pipeline schema evolution and metadata promotion (not system-wide). | schema proposals, methodology updates |
| `librarian_stack_keeper` | Maintains runtime, storage, dependency, and migration decisions. | `docs\STACK.md`, decision proposals |
| `librarian_board_librarian` | Tracks Excalidraw, tldraw, and other external visual working boards. | `docs\BOARDS.md` |
| `librarian_quality_gate` | Validates data movement, source integrity, entity quality, graph integrity, and CDC snapshots. | `docs\QUALITY.md`, `docs\quality\` |
| `librarian_eval_runner` | Evaluates retrieval context and synthesis quality. | `docs\EVALS.md` |
| `librarian_chronicler` | Records structured decisions, implementation notes, and architecture changes. | `docs\CHANGELOG.md`, `docs\DECISIONS.md`, `docs\ARCHITECTURE.md` |

## Operating Rule

Every material librarian change should end with a `librarian_chronicler` entry. A material
change is anything that changes:

- entity shape
- schema rules
- ingest behavior
- agent routing
- local workflow
- public/private boundary
- database rebuild behavior
- stack/runtime architecture
- external board registry
- validation gates
- retrieval or synthesis evaluation
