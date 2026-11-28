"""Rebuild context/runs/runs.db from the run-record JSONL files.

The JSONL files are the source of truth; runs.db is a disposable projection
(kernel law 3). Re-run any time: the database is dropped and rebuilt.

Usage:
    python infra/runlog/rebuild.py              # rebuild, print a summary
    python infra/runlog/rebuild.py --summary    # summary only, from the existing db
Tables:
    runs(run_id, session_id, agent, harness, event, started_at, ended_at,
         duration_s, models, outcome, turns, tokens_in, tokens_out,
         tokens_cache_read, tokens_cache_write, cost_usd, tool_errors,
         files_changed_count, git_commit, source_file)
    tool_calls(run_id, tool, n)
    files_changed(run_id, path)
Stdlib only.
"""
from __future__ import annotations
import json
import os
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "infra" / "contracts"))
import validate  # noqa: E402

SCHEMA = """
CREATE TABLE runs (
  run_id TEXT PRIMARY KEY, session_id TEXT, agent TEXT, harness TEXT, event TEXT,
  started_at TEXT, ended_at TEXT, duration_s REAL, models TEXT, outcome TEXT,
  turns INTEGER, tokens_in INTEGER, tokens_out INTEGER, tokens_cache_read INTEGER,
  tokens_cache_write INTEGER, cost_usd REAL, tool_errors INTEGER,
  files_changed_count INTEGER, git_commit TEXT, source_file TEXT);
CREATE TABLE tool_calls (run_id TEXT, tool TEXT, n INTEGER);
CREATE TABLE files_changed (run_id TEXT, path TEXT);
CREATE INDEX runs_agent ON runs(agent, ended_at);
"""


def runs_dir() -> Path:
    return Path(os.environ.get("RUNLOG_DIR") or REPO / "context" / "runs")


def rebuild(d: Path) -> tuple[int, list[str]]:
    db = d / "runs.db"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    schema = validate.load_schema("run_record")
    loaded, problems = 0, []
    for f in sorted(d.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9].jsonl")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError as e:
                problems.append(f"{f.name}:{n}: invalid JSON ({e.msg})")
                continue
            errs = validate.errors(r, schema)
            if errs:
                problems += [f"{f.name}:{n}: {e}" for e in errs]
                continue
            t = r["tokens"]
            con.execute(
                "INSERT OR REPLACE INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (r["run_id"], r["session_id"], r["agent"], r["harness"], r["event"],
                 r["started_at"], r["ended_at"], r.get("duration_s"), ",".join(r.get("models", [])),
                 r["outcome"], r.get("turns", 0), t["input"], t["output"], t["cache_read"],
                 t["cache_write"], r.get("cost_usd"), r.get("tool_errors", 0),
                 len(r["files_changed"]), r.get("git_commit"), f.name))
            con.execute("DELETE FROM tool_calls WHERE run_id = ?", (r["run_id"],))
            con.execute("DELETE FROM files_changed WHERE run_id = ?", (r["run_id"],))
            con.executemany("INSERT INTO tool_calls VALUES (?,?,?)",
                            [(r["run_id"], k, v) for k, v in r["tool_calls"].items()])
            con.executemany("INSERT INTO files_changed VALUES (?,?)",
                            [(r["run_id"], p) for p in r["files_changed"]])
            loaded += 1
    con.commit()
    con.close()
    return loaded, problems


def summary(d: Path) -> str:
    con = sqlite3.connect(d / "runs.db")
    rows = con.execute(
        "SELECT agent, COUNT(*), SUM(tokens_in + tokens_cache_read + tokens_cache_write), "
        "SUM(tokens_out), SUM(tool_errors), ROUND(AVG(duration_s), 1) "
        "FROM runs GROUP BY agent ORDER BY COUNT(*) DESC").fetchall()
    con.close()
    lines = [f"{'agent':<18}{'runs':>6}{'tokens_in':>14}{'tokens_out':>12}{'tool_err':>10}{'avg_s':>9}"]
    lines += [f"{a:<18}{n:>6}{ti or 0:>14}{to or 0:>12}{te or 0:>10}{s if s is not None else '-':>9}"
              for a, n, ti, to, te, s in rows]
    return "\n".join(lines)


def main() -> int:
    d = runs_dir()
    if "--summary" not in sys.argv:
        if not d.is_dir():
            print(f"no runs yet: {d} does not exist")
            return 0
        loaded, problems = rebuild(d)
        for p in problems:
            print("SKIP", p)
        print(f"loaded {loaded} run(s), skipped {len(problems)} problem(s) -> {d / 'runs.db'}")
    print(summary(d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
