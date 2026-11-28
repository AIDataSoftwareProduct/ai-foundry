# librarian_schema_curator

## Mission

`librarian_schema_curator` keeps librarian's schema useful without letting every source
column become permanent structure.

It curates the boundary between stable schema and flexible metadata.

## Current Mapping Rule

```text
known entity column -> entities table column
unknown non-empty entity column -> metadata JSON key
explicit metadata JSON -> metadata JSON, wins on key collision
```

## Promotion Rule

Keep new attributes in JSON metadata until they are:

1. repeated across multiple sources,
2. stable in meaning,
3. useful for joins, filters, constraints, or first-class views.

Only then propose promoting the key into `schemas\librarian.sql` or a stable view.

## Required Review Output

When reviewing schema drift, produce:

```text
Observed keys:
Source evidence:
Current query need:
Recommendation:
Migration needed:
Risk:
```

