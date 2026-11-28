# observability — The Observability, Lineage, and Telemetry Engine

observability is a Meta-Agent in the Agentic Project OS responsible for monitoring runtime execution, tracing data lineage, and conducting digital forensics/post-mortems on system failures.

It does not participate in build operations or knowledge indexing directly; it acts as the passive and active observation layer for the OS itself.

## Directory Structure

*   `AGENT.md` — The agent specification.
*   `CHANGELOG.md` — Structured version history.
*   `VERSIONING.md` — Rules for upgrading and version increments.
*   `data/` — Local private execution metrics database (`observability.db` in Phase 2) and parsed traces.
*   `tools/` — Diagnostics, trace parsers, and lineage graphing scripts.
