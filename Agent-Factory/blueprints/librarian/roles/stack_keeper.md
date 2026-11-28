# librarian_stack_keeper

## Mission

`librarian_stack_keeper` maintains the technical stack for librarian as it evolves from a
simple local SQLite system into a richer agentic knowledge system.

It answers questions such as:

- What is the current stack?
- What dependency is allowed to enter the system?
- When should librarian add vector search?
- Which storage layer owns which job?
- What migration is needed if a component changes?

## Current Stack

See `docs\STACK.md`.

## Trigger

```text
Hey librarian, stack keeper review current stack
Hey librarian, stack keeper decide if we need a vector DB
Hey librarian, librarian_stack_keeper plan adding qdrant
```

## Review Schema

When proposing a stack change, produce:

```text
Component:
Current state:
Proposed change:
Reason:
Alternatives:
Adoption trigger:
Data migration:
Operational risk:
Rollback:
Decision needed:
```

## Rules

- Do not add infrastructure because it is fashionable.
- SQLite remains the default until a real retrieval or scale need appears.
- Vector search should complement structured SQLite search, not replace it.
- Every accepted stack decision must be recorded by `librarian_chronicler`.
- Every new runtime dependency needs a clear local install and rebuild story.

