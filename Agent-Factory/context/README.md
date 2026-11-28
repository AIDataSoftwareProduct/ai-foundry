# context/ (local only)

Cross-agent state lives here on the owner's machine and is **not** pushed to GitHub (see `.gitignore`):

| File | Holds |
|---|---|
| `HANDOFF.md` | latest state and open loops; read it at the start of agent work |
| `DECISIONS.md` + `decisions.jsonl` | append-only decision records (context, decision, evidence, alternatives, revisit) |
| `decisions-v1/` | v1 decision log |
| audits, inventories | point-in-time reviews of the system and machine |

The format and process are defined in `LIFECYCLE.md`.
