"""Evaluate local context retrieval and publish evidence-linked review proposals."""

import argparse
import hashlib
import json
import time
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import context_index as context

CASES = Path(__file__).with_name("factory_audit_cases.json")
RUNS = Path(__file__).resolve().parent / ".audit/runs"
REPORT = context.VAULT / "Capability map/Latest factory audit.md"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def outcome(db, case, model):
    start = time.monotonic()
    mode = case["mode"]
    if mode == "semantic" and not model:
        return {"status": "skipped", "reason": "No semantic model selected"}
    if mode == "graph":
        packet = context.packet(db, case["seed"], 24, hops=2)
        matches = [entry for entry in packet["neighbors"] if all(
            entry[key] == case[key] for key in ("relation", "hop")
        ) and entry["id"] == case["expected"] and entry["provenance"]]
        return {"status": "pass" if matches else "fail", "matched": len(matches),
                "provenance": [entry["provenance"] for entry in matches],
                "ms": round((time.monotonic() - start) * 1000)}
    rows = context.search(db, case["query"], case["limit"], model if mode == "semantic" else None)
    actual = [row["id"] for row in rows]
    rank = actual.index(case["expected"]) + 1 if case["expected"] in actual else None
    return {"status": "pass" if rank else "fail", "rank": rank, "results": actual,
            "ms": round((time.monotonic() - start) * 1000)}


def compare(rows, previous):
    prior_status = {row["id"]: row["status"] for row in previous["cases"]} if previous else {}
    return {
        row["id"]: "regression" if prior_status.get(row["id"]) == "pass" else "open gap"
        for row in rows if row["status"] in ("fail", "error")
    }, [row["id"] for row in rows
        if row["status"] == "pass" and prior_status.get(row["id"]) in ("fail", "error")]


def publish(run, previous, run_path):
    counts = Counter(case["status"] for case in run["cases"])
    proposals, recovered = compare(run["cases"], previous)
    lines = ["---", "cssclasses: [foundry-report]", f"audit_passed: {counts['pass']}",
             f"audit_findings: {len(proposals)}", "---", "", "# Latest factory audit", "",
             "[[Capability map/Factory self-assessment|Self-assessment]] · [[Playbooks/Factory audit loop|Audit loop]]",
             "", f"**{counts['pass']} passed** · {counts['fail']} failed · {counts['error']} errors · {counts['skipped']} skipped",
             "", f"Run: [{run['id']}]({run_path.as_uri()}) · Recorded {run['timestamp']} UTC.",
             f"Corpus: {run['corpus'][:12]} · Suite: {run['suite'][:12]} · Semantic model: {run['model'] or 'skipped'}.",
             "", "## Comparison", ""]
    if previous:
        lines.append(f"Compared with {previous['id']} on the same corpus, suite, and model.")
        lines.append("Recovered: " + (", ".join(recovered) or "none") + ".")
    else:
        lines.append("This run establishes a baseline for this corpus, suite, and model.")
    lines.extend(["", "## Proposals for review", ""])
    if proposals:
        for row in run["cases"]:
            if row["id"] in proposals:
                lines.append(f"- **{row['id']} · {proposals[row['id']]}**. {row['remedy']} Expected {row['expected']}.")
    else:
        lines.append("No failed or errored cases in this run.")
    lines.extend(["", "## Cases", "", "| Case | Mode | Result | Evidence |",
                  "| --- | --- | --- | --- |"])
    for row in run["cases"]:
        evidence = f"Rank {row['rank']}" if row.get("rank") else "Graph lineage" if row.get("matched") else "—"
        lines.append(f"| {row['id']} | {row['mode']} | {row['status']} | {evidence} |")
    pending = REPORT.with_name("." + uuid4().hex + ".tmp")
    pending.write_text("\n".join(lines) + "\n", encoding="utf-8")
    pending.replace(REPORT)


def latest_comparable(run):
    for path in sorted(RUNS.glob("*.json"), reverse=True):
        previous = json.loads(context.read(path))
        if all(previous[key] == run[key] for key in ("corpus", "suite", "model")):
            return previous
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="Evaluate semantic search using this local model")
    parser.add_argument("--label", default="audit", help="Name for this run")
    args = parser.parse_args()
    raw_cases = CASES.read_bytes()
    cases = json.loads(raw_cases.decode("utf-8-sig"))
    current = datetime.now(timezone.utc)
    RUNS.mkdir(parents=True, exist_ok=True)
    with closing(context.connection()) as db:
        db.execute("BEGIN")
        state = dict(db.execute("SELECT key,value FROM state"))
        run = {
            "id": current.strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid4().hex[:6],
            "timestamp": current.strftime("%Y-%m-%d %H:%M:%S"),
            "label": args.label,
            "corpus": state["fingerprint"],
            "suite": sha(raw_cases),
            "engine": sha(Path(context.__file__).read_bytes()),
            "grader": sha(Path(__file__).read_bytes()),
            "model": (state.get("model") or args.model) if args.model else None,
            "cases": [],
        }
        for case in cases:
            try:
                result = outcome(db, case, args.model)
            except (ValueError, OSError) as error:
                result = {"status": "error", "reason": str(error)}
            run["cases"].append(case | result)
    previous = latest_comparable(run)
    path = RUNS / (run["id"] + ".json")
    with path.open("x", encoding="utf-8") as output:
        json.dump(run, output, indent=2, ensure_ascii=False)
        output.write("\n")
    publish(run, previous, path)
    counts = Counter(case["status"] for case in run["cases"])
    print(f"{args.label}: {counts['pass']} pass, {counts['fail']} fail, {counts['error']} error, {counts['skipped']} skipped")
    for case in run["cases"]:
        if case["status"] != "pass":
            print(case["id"], case["status"], case.get("rank"), case.get("reason", ""))
    print(path.name)
    return 2 if counts["fail"] or counts["error"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
