# librarian Commands

Use these directly in Codex chat.

```text
Hey librarian, show tables
Hey librarian, show schema
Hey librarian, show entities
Hey librarian, show claims
Hey librarian, search ontology drift
Hey librarian, show entity langgraph
Hey librarian, rebuild
Hey librarian, ingest C:\path\to\file.md
Hey librarian, synthesize current thesis
Hey librarian, schema curator review model metadata
Hey librarian, stack keeper review current stack
Hey librarian, stack keeper plan vector DB addition
Hey librarian, chronicler record this change
Hey librarian, chronicler show decisions
Hey librarian, add board https://excalidraw.com/...
Hey librarian, list boards
Hey librarian, quality gate run
Hey librarian, capture CDC snapshot
Hey librarian, run evals
```

Short form also works:

```text
librarian show entities
librarian search local first
librarian rebuild
librarian chronicler record this change
librarian stack keeper review
librarian list boards
librarian quality gate run
librarian run evals
```

The intended behavior is:

1. You issue a natural librarian command.
2. Codex reads `AGENT.md`.
3. Codex uses the local markdown files and DB.
4. Codex renders the result here as text or Markdown tables.
