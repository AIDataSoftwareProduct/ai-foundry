# librarian Stack

Date: 2026-05-14
Owner: `librarian_stack_keeper`
Status: v1

## Current Stack

| Layer | Current component | Role | Source of truth | Status |
| --- | --- | --- | --- | --- |
| Operator interface | Codex chat | Natural-language librarian trigger and orchestration | `AGENT.md`, `COMMANDS.md` | active |
| Agent roles | Markdown operating contracts | Sub-agent responsibility boundaries | `agents\` | active |
| Durable source records | Markdown | Normalized source documents | `data\normalized\` | active |
| Structured facts | Markdown tables | Editable entities, claims, edges | `data\*.md` | active |
| Query index | SQLite | Rebuilt relational database | `data\knowledge.db` | active |
| Text search | SQLite FTS5 | Search over chunks | generated DB | active |
| Flexible attributes | JSON metadata | Source-specific evolving fields | `data\entities.md` | active |
| Vector search | None | Semantic retrieval over chunks/entities | not implemented | candidate |

## Stack Principles

- Local-first by default.
- Public repo contains reusable code and method only.
- Markdown remains editable source of truth while librarian is changing quickly.
- SQLite is the default query engine until retrieval needs exceed it.
- Vector search is an additive retrieval layer, not a replacement for relational
  source-of-truth tables.
- New dependencies require a clear adoption trigger and rollback plan.

## Candidate Additions

| Candidate | Purpose | Adoption trigger | Current recommendation |
| --- | --- | --- | --- |
| Vector DB or local vector index | Semantic retrieval and similarity search | FTS fails on conceptual retrieval or chunk/entity count grows enough to need embeddings | wait, design interface first |
| Embedding model | Create vectors for chunks/entities | Same as vector DB trigger | wait |
| Agent command runner | Make `Hey librarian` commands executable through a stable CLI | Repeated manual command routing becomes friction | likely useful soon |
| Board registry automation | Add/list/update board URLs from chat | More than a few external boards become active | useful now as markdown registry |

## Vector DB Decision Gate

Add vector search only when at least one is true:

| Signal | Meaning |
| --- | --- |
| FTS misses obvious conceptual matches | Keyword search is too brittle |
| Source chunks exceed manual inspection scale | Retrieval needs ranking |
| Synthesis requires nearest-neighbor evidence | Semantic recall matters |
| Entities need similarity clustering | Alias/family detection becomes important |

When adopted, keep SQLite as the system of record and store vector IDs as derived
indexes that can be rebuilt.
