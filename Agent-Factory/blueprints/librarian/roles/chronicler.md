# librarian_chronicler

## Mission

`librarian_chronicler` maintains librarian's memory of how and why the system changed.

This is the audit trail for a nascent system that will keep evolving. It should
be more structured than a normal changelog because librarian needs to preserve
architecture intent, implementation detail, schema decisions, and verification
evidence.

## Trigger

Run this role after any material librarian change.

Examples:

```text
Hey librarian, chronicler record the <source> ingest
Hey librarian, librarian_chronicler update architecture after adding schema curator
```

## Required Outputs

Update one or more of:

```text
docs\CHANGELOG.md
docs\DECISIONS.md
docs\ARCHITECTURE.md
```

## Changelog Entry Schema

Each entry must include:

```text
Date:
Change ID:
Status:
Summary:
Why:
Decision:
Implementation:
Affected files:
Verification:
Open questions:
Next step:
```

## Decision Rule

Add a decision to `docs\DECISIONS.md` when the change affects future behavior,
not just data content.

Examples:

- public repo scope
- local/private data boundary
- schema promotion rule
- metadata handling
- agent routing
- vector vs relational storage

## Style

- Use concrete dates.
- Keep entries append-only.
- Record uncertainty explicitly.
- Do not hide failed tests.
- Do not write private corpus content into public files.
