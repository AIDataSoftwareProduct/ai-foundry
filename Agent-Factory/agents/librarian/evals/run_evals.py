"""Librarian retrieval eval (level 3).

For each task in tasks.jsonl, sends the natural-language question through the
same search path the agent uses (scripts/search.py: retrieve) and
checks whether an expected source appears in the top-K results. Tasks with
expect_sources [] are negatives: they pass only when search abstains (LIB-003).

Writes evals/results/<UTC timestamp>.json with per-task outcomes, the git
commit, and a hash of tasks.jsonl, so runs are comparable over time.
Usage (from agents/librarian):  uv run python evals/run_evals.py [--k 5] [--label text]
Exit code 0 always (it measures; it doesn't gate). Stdlib only.
"""
from __future__ import annotations
import argparse, hashlib, json, sqlite3, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import search  # noqa: E402  (the agent's real search code)

TASKS = ROOT / "evals" / "tasks.jsonl"
RESULTS = ROOT / "evals" / "results"
DB = ROOT / "data" / "knowledge.db"


def retrieve(con: sqlite3.Connection, question: str, k: int) -> tuple[list[str], str | None]:
    """Same path as the CLI (search.retrieve, LIB-007), returning source ids."""
    try:
        return [r[0] for r in search.retrieve(con, question, k)], None
    except sqlite3.OperationalError as e:
        return [], f"fts error: {e}"


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    raw = TASKS.read_bytes()
    tasks = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    con = sqlite3.connect(DB)
    out = []
    for t in tasks:
        got, err = retrieve(con, t["question"], args.k)
        exp = t["expect_sources"]
        if exp:   # positive: an expected source must be in the top-k
            hit = any(s in got for s in exp)
            reason = err or ("" if hit else ("no results" if not got else f"wrong sources: {sorted(set(got))}"))
        else:     # negative (LIB-003): the answer is not in the index, so search must return nothing
            hit = not got and not err
            reason = err or ("" if hit else f"should abstain, returned: {sorted(set(got))}")
        kind = "negative" if not exp else ("pdf" if t.get("grounding", "").startswith("LIB-003") else "regression")
        out.append({"id": t["id"], "kind": kind, "pass": hit, "got": got, "reason": reason})
    passed = sum(o["pass"] for o in out)
    ts = datetime.now(timezone.utc)
    result = {
        "run_at": ts.isoformat(timespec="seconds"), "label": args.label, "k": args.k,
        "git_commit": git_commit(), "tasks_sha256": hashlib.sha256(raw).hexdigest()[:12],
        "passed": passed, "total": len(out), "pass_rate": round(passed / len(out), 3),
        "by_kind": {k: f"{sum(o['pass'] for o in out if o['kind'] == k)}/{sum(o['kind'] == k for o in out)}"
                    for k in ("regression", "pdf", "negative") if any(o["kind"] == k for o in out)},
        "tasks": out,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / f"{ts.strftime('%Y%m%dT%H%M%SZ')}.json"
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"{passed}/{len(out)} passed (top-{args.k})  {result['by_kind']}  ->  {path.relative_to(ROOT)}")
    for o in out:
        if not o["pass"]:
            print(f"  FAIL {o['id']}: {o['reason']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
