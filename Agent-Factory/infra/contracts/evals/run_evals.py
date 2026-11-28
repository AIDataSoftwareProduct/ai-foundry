"""Contracts eval (phase 2 outcome gate).

Outcome: the golden handoff envelope, architect plan and roadmap pass; 5 broken
envelopes, 3 broken plans and 4 broken roadmap items are each rejected with
the offending field named; and, where they exist on this machine, the real
roadmaps (blueprints/*/ROADMAP.md) and saved architect outputs
(agents/architect/evals/outputs/*/*.md) are checked too (R- tasks).

The C- tasks are the gate (exit code). The R- tasks audit real files and are
reported separately: a failure there is a finding about the data, not the code.

Usage (from the repo root):
    uv run --no-project --with pyyaml python infra/contracts/evals/run_evals.py [--label text]
Writes infra/contracts/evals/results/<UTC timestamp>.json. Exit 1 if any task fails.
"""
from __future__ import annotations
import argparse
import copy
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "infra" / "contracts"))
import validate  # noqa: E402


def one(path: Path):
    recs = validate.load_records(path)
    assert len(recs) == 1 and not isinstance(recs[0][1], validate.ParseError), recs
    return recs[0][1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    results: list[dict] = []

    def task(tid: str, errs: list[str], expect_field: str | None):
        """expect_field None = must pass; otherwise must fail naming that field."""
        if expect_field is None:
            ok, detail = not errs, errs
        else:
            ok = any(expect_field in e for e in errs)
            detail = [] if ok else [f"expected an error naming {expect_field}", *errs]
        results.append({"id": tid, "pass": ok, "detail": detail})

    plan = one(FIX / "architect_plan.good.md")
    env = json.loads((FIX / "handoff_envelope.good.json").read_text(encoding="utf-8"))
    env["payload"] = plan
    roadmap = [o for _, o in validate.load_records(FIX / "roadmap.good.md")]

    # golden
    task("C-01 golden architect plan passes", validate.check(plan, "architect_plan"), None)
    task("C-02 golden envelope (with plan payload) passes", validate.check(env, "handoff_envelope"), None)
    task("C-03 golden roadmap (3 items, 3 stages) passes",
         [e for item in roadmap for e in validate.check(item, "roadmap_item")], None)

    # broken envelopes
    def env_with(mut):
        e = copy.deepcopy(env)
        mut(e)
        return validate.check(e, "handoff_envelope")
    task("C-04 envelope without to_agent", env_with(lambda e: e.pop("to_agent")), "$.to_agent")
    task("C-05 envelope with free-text kind", env_with(lambda e: e.update(kind="please build this")), "$.kind")
    task("C-06 envelope with no acceptance criteria", env_with(lambda e: e.update(acceptance_criteria=[])), "$.acceptance_criteria")
    task("C-07 envelope whose plan payload lacks premortem", env_with(lambda e: e["payload"].pop("premortem")), "$.payload.premortem")
    task("C-08 envelope naming an unknown payload contract", env_with(lambda e: e.update(payload_schema="mystery")), "$.payload_schema")

    # broken plans
    def plan_with(mut):
        p = copy.deepcopy(plan)
        mut(p)
        return validate.check(p, "architect_plan")
    task("C-09 plan with only one option", plan_with(lambda p: p.update(options=p["options"][:1])), "$.options")
    task("C-10 plan with unmeasurable outcome", plan_with(lambda p: p.update(outcome="citations get better")), "$.outcome")
    task("C-11 plan routed to an unknown owner", plan_with(lambda p: p.update(next_owner="the team")), "$.next_owner")

    # broken roadmap items (stage rules from LIFECYCLE.md)
    def item_with(i, mut):
        it = copy.deepcopy(roadmap[i])
        mut(it)
        return validate.check(it, "roadmap_item")
    task("C-12 roadmap item with unknown stage", item_with(1, lambda it: it.update(stage="doing")), "$.stage")
    task("C-13 outcomes-plan item without eval tasks", item_with(0, lambda it: it.update(evals="")), "$.evals")
    task("C-14 execution item without blueprint approval", item_with(0, lambda it: it.update(stage="execution")), "$.gates.blueprint")
    task("C-15 done item without result", item_with(2, lambda it: it.update(result="")), "$.result")

    # real files on this machine (absent in a fresh clone: those tasks are skipped, not failed)
    for rm in sorted(REPO.glob("blueprints/*/ROADMAP.md")):
        errs = validate.validate_file("roadmap_item", rm)
        task(f"R-roadmap {rm.parent.name}", errs, None)
    for out in sorted(REPO.glob("agents/architect/evals/outputs/*/*.md")):
        errs = validate.validate_file("architect_plan", out)
        task(f"R-plan {out.parent.name}/{out.name}", errs, None)

    gate = [r for r in results if r["id"].startswith("C-")]
    audit = [r for r in results if r["id"].startswith("R-")]
    passed = sum(r["pass"] for r in gate)
    for r in results:
        print(("PASS " if r["pass"] else "FAIL ") + r["id"] + ("" if r["pass"] else f"  {r['detail'][:4]}"))
    print(f"contract tests {passed}/{len(gate)} passed; real-file audit {sum(r['pass'] for r in audit)}/{len(audit)} clean")
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    except Exception:
        commit = "unknown"
    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (out_dir / f"{stamp}.json").write_text(json.dumps({
        "eval": "contracts", "ran_at": stamp, "git_commit": commit, "label": args.label,
        "passed": passed, "total": len(gate),
        "audit_clean": sum(r["pass"] for r in audit), "audit_total": len(audit), "tasks": results}, indent=2), encoding="utf-8")
    return 0 if passed == len(gate) else 1


if __name__ == "__main__":
    sys.exit(main())
