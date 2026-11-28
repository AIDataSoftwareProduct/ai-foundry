"""Run-ledger eval (phase 1 outcome gate).

Outcome: 10 scripted runs produce 10 valid run records with exact token,
tool and file totals; the validator rejects 3 malformed records and names the
field; the hook survives bad input without failing the session; the SQLite
projection loads every valid record.

Each task builds a synthetic Claude Code transcript in the same JSONL shape
Claude Code writes, pipes a hook payload to hook.py exactly as Claude Code
would, and compares the record with hand-computed expectations. Everything
runs in a temp folder; nothing touches context/runs/.

Usage (from the repo root):  python infra/runlog/evals/run_evals.py [--label text]
Writes infra/runlog/evals/results/<UTC timestamp>.json. Exit 1 if any task fails.
Stdlib only.
"""
from __future__ import annotations
import argparse
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
HOOK = REPO / "infra" / "runlog" / "hook.py"
REBUILD = REPO / "infra" / "runlog" / "rebuild.py"
sys.path.insert(0, str(REPO / "infra" / "contracts"))
import validate  # noqa: E402


# ---------- transcript builders -------------------------------------------------
def user(text, ts):
    return {"type": "user", "timestamp": ts, "message": {"role": "user", "content": text}}


def tool_result(ts, error=False):
    return {"type": "user", "timestamp": ts, "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "t", "content": "x", "is_error": error}]}}


def assistant(msg_id, ts, blocks, usage, model="claude-sonnet-4-5"):
    """One API response, written one line per content block (as Claude Code does)."""
    return [{"type": "assistant", "timestamp": ts, "message": {
        "id": msg_id, "model": model, "role": "assistant", "content": [b], "usage": usage}}
        for b in blocks]


def text(t):
    return {"type": "text", "text": t}


def tool(name, **inp):
    return {"type": "tool_use", "id": "t", "name": name, "input": inp}


def u(i, o, cr=0, cw=0):
    return {"input_tokens": i, "output_tokens": o, "cache_read_input_tokens": cr,
            "cache_creation_input_tokens": cw}


# ---------- tasks: (id, hook payload extras, transcript lines, expectations) ----
def tasks():
    t0 = "2026-11-20T10:00:00.000Z"
    return [
        ("RL-01 single-turn main session", {"hook_event_name": "SessionEnd", "reason": "logout"},
         [user("hi", t0), *assistant("m1", "2026-11-20T10:00:05.000Z", [text("hello")], u(10, 5))],
         {"agent": "main", "tokens": {"input": 10, "output": 5, "cache_read": 0, "cache_write": 0},
          "turns": 1, "duration_s": 5.0, "outcome": "logout", "tool_calls": {}}),
        ("RL-02 usage counted once per message id", {"hook_event_name": "SessionEnd", "reason": "other"},
         [user("edit it", t0),
          *assistant("m1", "2026-11-20T10:00:03.000Z", [text("ok"), tool("Edit", file_path="a.md"), tool("Read", file_path="b.md")], u(100, 40, 900, 50)),
          tool_result("2026-11-20T10:00:04.000Z"),
          *assistant("m2", "2026-11-20T10:00:09.000Z", [text("done")], u(5, 7, 1000, 0))],
         {"tokens": {"input": 105, "output": 47, "cache_read": 1900, "cache_write": 50},
          "tool_calls": {"Edit": 1, "Read": 1}, "files_changed": ["a.md"], "turns": 1}),
        ("RL-03 tool errors counted", {"hook_event_name": "SessionEnd", "reason": "other"},
         [user("run", t0), *assistant("m1", t0, [tool("Bash", command="x")], u(1, 1)),
          tool_result(t0, error=True), *assistant("m2", t0, [tool("Bash", command="y")], u(1, 1)),
          tool_result(t0, error=True), *assistant("m3", t0, [text("gave up")], u(1, 1))],
         {"tool_errors": 2, "tool_calls": {"Bash": 2}, "tokens": {"input": 3, "output": 3, "cache_read": 0, "cache_write": 0}}),
        ("RL-04 files deduplicated across edit tools", {"hook_event_name": "SessionEnd", "reason": "other"},
         [user("w", t0), *assistant("m1", t0, [tool("Write", file_path="x.py"), tool("Edit", file_path="x.py"),
                                               tool("NotebookEdit", notebook_path="n.ipynb"), tool("Edit", file_path="y.py")], u(1, 1))],
         {"files_changed": ["x.py", "n.ipynb", "y.py"], "tool_calls": {"Write": 1, "Edit": 2, "NotebookEdit": 1}}),
        ("RL-05 multiple models listed once each", {"hook_event_name": "SessionEnd", "reason": "other"},
         [user("a", t0), *assistant("m1", t0, [text("x")], u(1, 1), model="claude-opus-4-5"),
          user("b", t0), *assistant("m2", t0, [text("y")], u(1, 1), model="claude-sonnet-4-5"),
          *assistant("m3", t0, [text("z")], u(0, 0), model="<synthetic>")],
         {"models": ["claude-opus-4-5", "claude-sonnet-4-5"], "turns": 2}),
        ("RL-06 librarian subagent uses its own transcript", {"hook_event_name": "SubagentStop", "agent_type": "librarian", "agent_id": "a1"},
         [user("find sources on RAG", t0), *assistant("s1", t0, [tool("Bash", command="uv run python scripts/search.py")], u(20, 10)),
          tool_result(t0), *assistant("s2", t0, [text("cited answer")], u(30, 60))],
         {"agent": "librarian", "event": "SubagentStop", "outcome": "completed",
          "tokens": {"input": 50, "output": 70, "cache_read": 0, "cache_write": 0}, "tool_calls": {"Bash": 1}}),
        ("RL-07 architect subagent, read-only", {"hook_event_name": "SubagentStop", "agent_type": "architect", "agent_id": "a2"},
         [user("frame LIB-003", t0), *assistant("s1", t0, [tool("Read", file_path="LIFECYCLE.md"), tool("Grep", pattern="LIB-003")], u(200, 0)),
          tool_result(t0), *assistant("s2", t0, [text("```yaml\nitem: LIB-003\n```")], u(10, 400))],
         {"agent": "architect", "files_changed": [], "tool_calls": {"Read": 1, "Grep": 1}}),
        ("RL-08 missing transcript still yields a valid record", {"hook_event_name": "SessionEnd", "reason": "clear", "transcript_path": "/nonexistent/x.jsonl"},
         None,
         {"outcome": "clear; transcript unavailable", "tokens": {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}}),
        ("RL-09 corrupt lines skipped", {"hook_event_name": "SessionEnd", "reason": "other"},
         ["{not json", user("q", t0), "[]", *assistant("m1", t0, [text("a")], u(3, 4))],
         {"tokens": {"input": 3, "output": 4, "cache_read": 0, "cache_write": 0}, "turns": 1}),
        ("RL-10 headless run named by environment", {"hook_event_name": "SessionEnd", "reason": "other", "_env": {"RUNLOG_AGENT": "weekly-qa", "RUNLOG_HARNESS": "headless"}},
         [user("run quality check", t0), *assistant("m1", t0, [tool("Bash", command="quality_check.py")], u(8, 2))],
         {"agent": "weekly-qa", "harness": "headless"}),
    ]


MALFORMED = [
    ("RL-11 missing required field", lambda r: r.pop("tokens"), "$.tokens: required field missing"),
    ("RL-12 negative token count", lambda r: r["tokens"].update(output=-5), "$.tokens.output"),
    ("RL-13 unknown harness", lambda r: r.update(harness="langgraph"), "$.harness"),
]


def run_hook(payload: dict, env_extra: dict, runs: Path, stdin: str | None = None) -> int:
    env = {**os.environ, "RUNLOG_DIR": str(runs), **env_extra}
    for k in ("RUNLOG_AGENT", "RUNLOG_HARNESS"):
        if k not in env_extra:
            env.pop(k, None)
    p = subprocess.run([sys.executable, str(HOOK)], input=stdin if stdin is not None else json.dumps(payload),
                       text=True, capture_output=True, env=env, timeout=30)
    return p.returncode


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        runs = tmp / "runs"
        schema = validate.load_schema("run_record")
        good_record = None
        for i, (tid, extras, lines, expect) in enumerate(tasks()):
            extras = dict(extras)
            env_extra = extras.pop("_env", {})
            payload = {"session_id": f"sess{i:04d}-0000", "cwd": str(REPO), **extras}
            if lines is not None:
                tp = tmp / f"t{i}.jsonl"
                tp.write_text("\n".join(l if isinstance(l, str) else json.dumps(l) for l in lines) + "\n", encoding="utf-8")
                key = "agent_transcript_path" if extras.get("hook_event_name") == "SubagentStop" else "transcript_path"
                payload[key] = str(tp)
            before = sum(1 for f in runs.glob("2*.jsonl") for _ in f.open()) if runs.exists() else 0
            code = run_hook(payload, env_extra, runs)
            recs = [json.loads(l) for f in sorted(runs.glob("2*.jsonl")) for l in f.open()] if runs.exists() else []
            fails = []
            if code != 0:
                fails.append(f"hook exit {code}")
            if len(recs) != before + 1:
                fails.append(f"expected 1 new record, got {len(recs) - before}")
            else:
                rec = recs[-1]
                good_record = good_record or rec
                fails += validate.errors(rec, schema)
                for k, v in expect.items():
                    if rec.get(k) != v:
                        fails.append(f"{k}: expected {v!r}, got {rec.get(k)!r}")
            results.append({"id": tid, "pass": not fails, "detail": fails})

        rejected = runs / "rejected.jsonl"
        results.append({"id": "RL-14 no record rejected by the hook", "pass": not rejected.exists(),
                        "detail": [] if not rejected.exists() else rejected.read_text().splitlines()})

        for tid, mutate, must_name in MALFORMED:
            bad = json.loads(json.dumps(good_record))
            mutate(bad)
            errs = validate.errors(bad, schema)
            ok = any(must_name in e for e in errs)
            results.append({"id": tid, "pass": ok, "detail": errs if not ok else []})

        code = run_hook({}, {}, runs, stdin="this is not json")
        log = runs / "hook-errors.log"
        results.append({"id": "RL-15 bad hook input: exit 0 and logged", "pass": code == 0 and log.exists(),
                        "detail": [] if code == 0 and log.exists() else [f"exit {code}, log {log.exists()}"]})

        p = subprocess.run([sys.executable, str(REBUILD)], env={**os.environ, "RUNLOG_DIR": str(runs)},
                           capture_output=True, text=True, timeout=30)
        n = sqlite3.connect(runs / "runs.db").execute("SELECT COUNT(*) FROM runs").fetchone()[0] if (runs / "runs.db").exists() else 0
        results.append({"id": "RL-16 projection loads all 10 records", "pass": p.returncode == 0 and n == 10,
                        "detail": [] if n == 10 else [f"loaded {n}", p.stdout[-500:], p.stderr[-500:]]})

    passed = sum(r["pass"] for r in results)
    for r in results:
        print(("PASS " if r["pass"] else "FAIL ") + r["id"] + ("" if r["pass"] else f"  {r['detail']}"))
    print(f"{passed}/{len(results)} passed")
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    except Exception:
        commit = "unknown"
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (out / f"{stamp}.json").write_text(json.dumps({
        "eval": "runlog", "ran_at": stamp, "git_commit": commit, "label": args.label,
        "passed": passed, "total": len(results), "tasks": results}, indent=2), encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
