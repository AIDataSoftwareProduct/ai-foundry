"""Claude Code hook: turn a finished session or subagent into one run record.

Wire it to the SessionEnd and SubagentStop hook events (see README.md). Claude
Code passes the hook input as JSON on stdin; this script reads the transcript
it points to, sums token usage, counts tool calls and edited files, and appends
one record to context/runs/YYYY-MM.jsonl (schema: infra/contracts/run_record).

It never blocks or fails the session: every error is caught, logged to
context/runs/hook-errors.log, and the script exits 0.

Environment overrides:
    RUNLOG_DIR      where records go (default: <repo>/context/runs)
    RUNLOG_AGENT    agent name for a main session (default: "main")
    RUNLOG_HARNESS  claude-code | codex | headless (default: claude-code)
Stdlib only.
"""
from __future__ import annotations
import json
import os
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "infra" / "contracts"))
import validate  # noqa: E402

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def out_dir() -> Path:
    return Path(os.environ.get("RUNLOG_DIR") or REPO / "context" / "runs")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse_ts(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def summarize_transcript(path: str | None) -> dict:
    """Read a Claude Code transcript (JSONL) and return usage and activity totals.

    Usage is counted once per assistant message id: one API response is written
    as several lines (one per content block) that repeat the same usage.
    """
    s = {
        "started_at": None, "ended_at": None, "models": [], "turns": 0,
        "tokens": {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0},
        "tool_calls": {}, "tool_errors": 0, "files_changed": [], "readable": False,
    }
    if not path or not Path(path).is_file():
        return s
    usage_by_msg: dict[str, dict] = {}
    files: list[str] = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(entry, dict):
            continue
        ts = entry.get("timestamp")
        if ts:
            s["started_at"] = s["started_at"] or ts
            s["ended_at"] = ts
        msg = entry.get("message") if isinstance(entry.get("message"), dict) else {}
        content = msg.get("content") if isinstance(msg.get("content"), list) else []
        if entry.get("type") == "user" and not entry.get("isMeta"):
            # a typed prompt: plain string, or blocks with no tool results in them
            raw = msg.get("content")
            if isinstance(raw, str) or (content and not any(
                    isinstance(b, dict) and b.get("type") == "tool_result" for b in content)):
                s["turns"] += 1
        for block in content:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                name = str(block.get("name", "unknown"))
                s["tool_calls"][name] = s["tool_calls"].get(name, 0) + 1
                fp = (block.get("input") or {}).get("file_path") or (block.get("input") or {}).get("notebook_path")
                if name in EDIT_TOOLS and fp and fp not in files:
                    files.append(str(fp))
            elif block.get("type") == "tool_result" and block.get("is_error"):
                s["tool_errors"] += 1
        if entry.get("type") == "assistant":
            model = msg.get("model")
            if model and model != "<synthetic>" and model not in s["models"]:
                s["models"].append(model)
            if isinstance(msg.get("usage"), dict):
                usage_by_msg[msg.get("id") or f"line-{len(usage_by_msg)}"] = msg["usage"]
    for u in usage_by_msg.values():
        s["tokens"]["input"] += int(u.get("input_tokens") or 0)
        s["tokens"]["output"] += int(u.get("output_tokens") or 0)
        s["tokens"]["cache_read"] += int(u.get("cache_read_input_tokens") or 0)
        s["tokens"]["cache_write"] += int(u.get("cache_creation_input_tokens") or 0)
    s["files_changed"] = files
    s["readable"] = True
    return s


def git_commit(cwd: str | None) -> str | None:
    try:
        r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=cwd or REPO,
                           capture_output=True, text=True, timeout=3)
        return r.stdout.strip() or None
    except Exception:
        return None


def build_record(hook: dict) -> dict:
    event = hook.get("hook_event_name") or "manual"
    session_id = str(hook.get("session_id") or "unknown")
    if event == "SubagentStop":
        agent = str(hook.get("agent_type") or "subagent")
        transcript = hook.get("agent_transcript_path")  # Claude Code >= 2.0.42
        if not transcript and hook.get("agent_id") and hook.get("transcript_path"):
            main = Path(hook["transcript_path"])
            guess = main.with_suffix("") / "subagents" / f"agent-{hook['agent_id']}.jsonl"
            transcript = str(guess) if guess.is_file() else None
        outcome = "completed"
        suffix = str(hook.get("agent_id") or agent)
    else:
        agent = os.environ.get("RUNLOG_AGENT") or "main"
        transcript = hook.get("transcript_path")
        outcome = str(hook.get("reason") or "ended")
        suffix = agent
    s = summarize_transcript(transcript)
    ended = s["ended_at"] or now_iso()
    start, end = parse_ts(s["started_at"]), parse_ts(ended)
    duration = round((end - start).total_seconds(), 1) if start and end else None
    if not s["readable"]:
        outcome = f"{outcome}; transcript unavailable"
    stamp = (end or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%S")
    return {
        "schema_version": 1,
        "run_id": f"run-{stamp}-{session_id[:8]}-{suffix}",
        "session_id": session_id,
        "agent": agent,
        "harness": os.environ.get("RUNLOG_HARNESS") or "claude-code",
        "event": event if event in ("SessionEnd", "SubagentStop") else "manual",
        "started_at": s["started_at"],
        "ended_at": ended,
        "duration_s": duration,
        "models": s["models"],
        "outcome": outcome,
        "turns": s["turns"],
        "tokens": s["tokens"],
        "cost_usd": None,  # prices change; take cost from OTel export when needed
        "tool_calls": s["tool_calls"],
        "tool_errors": s["tool_errors"],
        "files_changed": s["files_changed"],
        "cwd": hook.get("cwd"),
        "git_commit": git_commit(hook.get("cwd")),
        "transcript_path": transcript,
    }


def append(record: dict) -> Path:
    d = out_dir()
    d.mkdir(parents=True, exist_ok=True)
    problems = validate.errors(record, validate.load_schema("run_record"))
    name = "rejected.jsonl" if problems else f"{record['ended_at'][:7]}.jsonl"
    if problems:
        record = {"problems": problems, "record": record}
    target = d / name
    with target.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return target


def main() -> int:
    try:
        hook = json.loads(sys.stdin.read() or "{}")
        append(build_record(hook))
    except Exception:
        try:
            d = out_dir()
            d.mkdir(parents=True, exist_ok=True)
            with (d / "hook-errors.log").open("a", encoding="utf-8") as f:
                f.write(f"{now_iso()}\n{traceback.format_exc()}\n")
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
