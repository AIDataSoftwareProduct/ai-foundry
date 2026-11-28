# runlog: the run ledger

Every finished Claude Code session and every subagent run becomes one JSON line in `context/runs/YYYY-MM.jsonl` (git-ignored, laptop-only). `runs.db` is a SQLite projection rebuilt from those lines. This is the input the observability agent's spec expects (`blueprints/observability/SPEC.md` §4).

```
Claude Code ──SessionEnd / SubagentStop──▶ hook.py ──▶ context/runs/2026-11.jsonl ──rebuild.py──▶ runs.db
                (hook JSON on stdin)        reads transcript,     (source of truth)              (projection)
                                            validates record
```

## Set up (once, on the laptop)
From `Agent-Factory/` (the repo root):
```bash
uv run --no-project python infra/runlog/install.py --dry-run     # see what will be written
uv run --no-project python infra/runlog/install.py               # repo:  .claude/settings.local.json
uv run --no-project python infra/runlog/install.py --settings ../.claude/settings.local.json   # vault root, if you open Claude Code there
```
The installer merges two hook entries into the settings file and keeps everything already there. It writes absolute paths, so it works from either folder. `--remove` takes them out. Restart Claude Code (or open `/hooks`) to load them.

## Use
```bash
python infra/runlog/rebuild.py              # rebuild runs.db, print runs and tokens per agent
python infra/contracts/validate.py run_record context/runs/2026-11.jsonl
sqlite3 context/runs/runs.db "SELECT agent, COUNT(*), SUM(tokens_out) FROM runs GROUP BY agent"
```

## What a record holds
Schema: `infra/contracts/run_record.schema.json`. Per run: ids, agent, harness, event, start/end time and duration, models, outcome (the SessionEnd reason), user turns, tokens (input, output, cache read, cache write), tool calls by name, tool errors, files changed by Edit/Write/NotebookEdit, cwd, git commit, transcript path.

Design choices:
- **Tokens are counted once per API message id.** Claude Code writes one line per content block, each repeating the same usage; summing lines would overcount (eval RL-02).
- **`cost_usd` is left null.** Prices change; for cost, turn on Claude Code's OpenTelemetry export (`CLAUDE_CODE_ENABLE_TELEMETRY=1`) rather than hard-coding a price table.
- **The hook never breaks a session.** Errors go to `context/runs/hook-errors.log` and it exits 0. A record that fails the schema goes to `rejected.jsonl` with the reasons instead of the monthly file.
- **Subagent names** come from `agent_type` in the SubagentStop input. Some Claude Code versions omit it; those runs are recorded as `subagent`. Subagent transcripts need Claude Code 2.0.42 or later (`agent_transcript_path`).
- **Headless runs** (phase 4) set `RUNLOG_AGENT` and `RUNLOG_HARNESS=headless` so scheduled jobs are named in the ledger.
- **Codex** has no equivalent hook today; the schema already accepts `harness: codex` for when it does.

## Eval (phase 1 outcome gate)
```bash
python infra/runlog/evals/run_evals.py      # 16 tasks; writes infra/runlog/evals/results/<UTC>.json
```
RL-01..10: ten scripted sessions and subagents produce valid records with exact token, tool and file totals. RL-11..13: the validator rejects three malformed records and names the field. RL-14: nothing rejected by the hook. RL-15: bad hook input exits 0 and is logged. RL-16: the projection loads all ten.
