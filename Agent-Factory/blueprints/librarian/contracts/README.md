# Retrieval Infrastructure
*Shared retrieval contracts for the Agentic Project OS.*

Retrieval is coded and contracted once. Agents differ by what they ask and how they use the result, not by owning separate retrieval implementations.

## Current State

Current operational retrieval is librarian FTS over the legacy local workspace:

```text
librarian/
```

Source-of-truth data:

```text
librarian/data/normalized/*.md
librarian/data/claims.md
librarian/data/entities.md
librarian/data/edges.md
```

Generated projection:

```text
librarian/data/knowledge.db
```

## Contracts

- `librarian_fts_contract.md` - how agents request retrieval/context packs.
- `librarian_intake_contract.md` - how `librarian_ingestor` and other approved producers hand processed knowledge to librarian.

## Law

1. Markdown/source files are truth.
2. SQLite/FTS is a rebuildable projection.
3. Agents retrieve from shared interfaces; they do not copy knowledge into private folders.
4. librarian operates the blackboard; it does not own it.
5. librarian owns its own pipeline infra; agent-builder builds shared/non-librarian infra with two or more consumers from architect blueprints (SYS-DEC-0003).
6. librarian's ingest front (`librarian_ingestor`) produces provenance-clean processed knowledge; librarian core indexes it.
7. librarian's chronicle (`librarian_chronicler`) records knowledge-pipeline decisions/history; librarian core records knowledge state.
8. librarian is independent and optional context for other agents. No agent must use librarian unless the task needs knowledge context and librarian output improves confidence within cost/latency/guardrail limits.

## Future

When query pain appears, add:

```text
infra/retrieval/schemas/
infra/retrieval/tools/
infra/retrieval/data/    # generated, ignored when needed
```

Do not add embeddings/vector DB until corpus size and eval failures justify it.
