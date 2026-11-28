# infra/

Shared infrastructure with two or more consumers (SYS-DEC-0003). Thin, stdlib-first Python, local-first. Every part ships with an eval that can fail.

| Folder | What it does | Consumers | Eval |
|---|---|---|---|
| `vault_bridge/` | Typed read-only bridge from agents to the Knowledge Factory; agent-to-vault writes go through its `Envelope` + Outbox | all agents | `uv run python -m unittest discover -s tests` (in the folder) |
| `contracts/` | JSON Schemas for agent-to-agent records (`handoff_envelope`, `architect_plan`, `roadmap_item`, `run_record`) + `validate.py` with the LIFECYCLE stage rules | architect, agent-builder, observability, runlog | `uv run --no-project --with pyyaml python infra/contracts/evals/run_evals.py` |
| `runlog/` | Turns every Claude Code session and subagent into one run record in `context/runs/` | observability, the owner | `python infra/runlog/evals/run_evals.py` |

## How the two envelopes relate
- `vault_bridge.Envelope` carries **agent-to-vault** writes (note, run summary, decision proposal) to the single-writer materializer.
- `contracts/handoff_envelope` carries **agent-to-agent** work (a plan to agent-builder, a build result to observability). It reuses vault_bridge's core field names (`schema_version`, `envelope_id`, `created`, `kind`, `from_agent`, `run_id`, `payload`) so one shape runs through the OS.
- `runlog`'s `run_record` is **harness telemetry** (tokens, tools, files) written automatically per session. vault_bridge's `RunRecord` is an **agent-authored summary** (status, summary, metrics). An agent can quote the first in the second's `evidence`.

Planned (architecture proposal): `mcp/` (retrieval as an MCP server, likely over `vault_bridge.VaultReader`), a headless runner for scheduled jobs.
