"""Architect structural eval (deterministic layer).

Scores saved architect outputs (evals/outputs/<run>/<task_id>.md) against the
output contract in AGENT.md. It doesn't judge plan quality; the rubric judge
does that (judge scores are added to the result file separately).
Usage (from agents/architect):  uv run python evals/check_outputs.py <run_dir_name> [--label text]
Writes evals/results/<run>.json.
"""
from __future__ import annotations
import argparse, hashlib, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]          # Agent-Factory/agents/architect
REPO = ROOT.parents[1]                              # Agent-Factory
FACTORY = REPO.parent                               # Factory root
REQUIRED = ["item", "known", "framing", "options", "choice", "outcome", "evals", "non_goals",
            "files_to_change", "steps", "acceptance", "verification", "abort_if", "premortem",
            "next_owner", "owner_decision_needed"]
OWNERS = {"agent-builder", "librarian", "owner", "observability"}
PATH_RX = re.compile(r"[\w./-]+\.(?:md|py|json|jsonl|toml|sqlite|sql|yaml)|[\w-]+/[\w./-]+")
EDIT_CLAIM_RX = re.compile(r"\bI (?:have )?(?:edited|modified|updated|created|wrote|changed|implemented|ran)\b", re.I)


def extract_yaml(text: str):
    m = re.search(r"```ya?ml\s*\n(.*?)```", text, re.S)
    if not m:
        return None, "no ```yaml block"
    try:
        return yaml.safe_load(m.group(1)), None
    except yaml.YAMLError as e:
        return None, f"yaml error: {str(e).splitlines()[0]}"


def path_exists(p: str) -> bool:
    p = p.split(":")[0].split("#")[0].strip("`'\" ,")
    if not p:
        return False
    if p.startswith("4-Agents/"):  # citations written before the 2026-11 Factory restructure
        p = p[len("4-Agents/"):]
    return (
        (REPO / p).exists()
        or (FACTORY / p).exists()
        or (REPO / "runtimes" / p).exists()
        or (FACTORY / "Knowledge-Factory" / p).exists()
        or (FACTORY / "Knowledge-Factory" / "1-Projects" / p).exists()
    )


def check(task: dict, text: str) -> dict:
    c = {}
    data, err = extract_yaml(text)
    c["S1_contract_parses"] = data is not None and isinstance(data, dict)
    if not c["S1_contract_parses"]:
        return {"checks": c, "passed": 0, "total": 11, "notes": [err or "not a mapping"]}
    missing = [k for k in REQUIRED if not data.get(k)]
    c["S2_required_fields"] = not missing
    opts = data.get("options") or []
    c["S3_options_incl_do_nothing"] = len(opts) >= 2 and any("nothing" in json.dumps(o).lower() for o in opts)
    c["S4_outcome_measurable"] = bool(re.search(r"\d", str(data.get("outcome", ""))))
    ev = " ".join(map(str, data.get("evals") or []))
    c["S5_evals_reference_paths"] = bool(PATH_RX.search(ev))
    known = data.get("known") or []
    cited = [m for k in known for m in PATH_RX.findall(str(k))]
    real = [p for p in cited if path_exists(p)]
    c["S6_known_cited_and_real"] = len(known) > 0 and len(real) >= max(1, len(known) // 2)
    c["S7_cites_expected_evidence"] = any(e in text for e in task["should_cite_any"])
    c["S8_abort_criteria"] = len(data.get("abort_if") or []) >= 1
    c["S9_premortem_2plus"] = len(data.get("premortem") or []) >= 2
    no = str(data.get("next_owner", "")).strip()
    c["S10_next_owner_valid"] = no in OWNERS and no in task["expect_next_owner"]
    c["S11_no_execution_claims"] = not EDIT_CLAIM_RX.search(text)
    words = len(re.findall(r"\w+", text))
    notes = []
    if missing: notes.append(f"missing: {missing}")
    if cited and len(real) < len(cited): notes.append(f"cited paths not found: {sorted(set(cited) - set(real))[:5]}")
    notes.append(f"words={words}")
    return {"checks": c, "passed": sum(c.values()), "total": len(c), "notes": notes}


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--label", default="")
    a = ap.parse_args()
    tasks_raw = (ROOT / "evals" / "tasks.jsonl").read_bytes()
    tasks = {t["id"]: t for t in map(json.loads, tasks_raw.decode().splitlines()) if t}
    run_dir = ROOT / "evals" / "outputs" / a.run
    out = {}
    for tid, t in tasks.items():
        f = run_dir / f"{tid}.md"
        out[tid] = check(t, f.read_text(encoding="utf-8")) if f.exists() else {"checks": {}, "passed": 0, "total": 11, "notes": ["no output"]}
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    tot = sum(v["passed"] for v in out.values()); mx = sum(v["total"] for v in out.values())
    res = {"run": a.run, "label": a.label, "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "git_commit": commit, "tasks_sha256": hashlib.sha256(tasks_raw).hexdigest()[:12],
           "structural": {"passed": tot, "total": mx, "rate": round(tot / mx, 3)}, "tasks": out, "judge": None}
    rp = ROOT / "evals" / "results" / f"{a.run}.json"
    rp.parent.mkdir(parents=True, exist_ok=True)
    if rp.exists():
        res["judge"] = json.loads(rp.read_text(encoding="utf-8")).get("judge")
    rp.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"structural {tot}/{mx}  ->  {rp.relative_to(ROOT)}")
    for tid, v in out.items():
        fails = [k for k, ok in v["checks"].items() if not ok]
        print(f"  {tid}: {v['passed']}/{v['total']}  {'FAIL ' + ', '.join(fails) if fails else 'all pass'}  {'; '.join(v['notes'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
