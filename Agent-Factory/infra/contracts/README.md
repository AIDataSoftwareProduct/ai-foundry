# contracts

Kernel law 4: handoffs between agents are structured envelopes, never free text. These schemas are the envelopes; `validate.py` checks them (stdlib; PyYAML only for YAML and markdown inputs).

| Contract | Describes | Defined from |
|---|---|---|
| `handoff_envelope` | One agent-to-agent handoff; its `payload` is checked against the contract `payload_schema` names | `blueprints/architect/library/templates/handoff_envelope_template.md`, aligned with `vault_bridge.Envelope` |
| `architect_plan` | The YAML plan an architect run returns | `agents/architect/AGENT.md` "Output" (same required fields as `evals/check_outputs.py`) |
| `roadmap_item` | One item in `blueprints/<agent>/ROADMAP.md` | `LIFECYCLE.md` roadmap format |
| `run_record` | One harness session or subagent run | `infra/runlog/` |

`roadmap_item` adds the LIFECYCLE stage rules the schema subset can't express: from `outcomes-plan` on, an outcome with a number and eval tasks; from `blueprint` on, framing approved; from `execution` on, blueprint approved; `done` needs a result.

```bash
uv run --no-project --with pyyaml python infra/contracts/validate.py roadmap_item blueprints/*/ROADMAP.md
uv run --no-project --with pyyaml python infra/contracts/validate.py architect_plan agents/architect/evals/outputs/run-20261123-01/a01.md
python infra/contracts/validate.py handoff_envelope some-envelope.json
uv run --no-project --with pyyaml python infra/contracts/evals/run_evals.py
```
The eval checks golden fixtures, 12 broken records (each must be rejected naming its field), and, on the laptop, every real roadmap and saved architect output (R- tasks).
