"""Read the vault, validate ontology-backed workflows, and maintain derived coverage."""

import hashlib
import io
import json
import re
import sqlite3
from contextlib import closing, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import context_index as context

VAULT = context.VAULT
LAB = Path(__file__).resolve().parent
WORKFLOWS = VAULT / "Capability map/Workflows"
REPORT = VAULT / "Capability map/Vault maintenance.md"
STATE = LAB / "data/maintenance-state.json"
TRACES = LAB / "data/maintenance"
IMPLEMENTS = re.compile(r"^- implements:: \[\[([^]\n]+)\]\]$", re.M)


def save(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_name("." + uuid4().hex + ".tmp")
    pending.write_text(text, encoding="utf-8")
    pending.replace(path)


def field_value(line):
    key, separator, value = line.partition(":")
    if not separator or not value.strip():
        return key, ""
    value = value.strip()
    try:
        return key, json.loads(value)
    except ValueError:
        return key, value


def workflow_registry(available):
    records = {}
    errors = []
    duplicates = set()
    for path in sorted(WORKFLOWS.glob("*.md")):
        if not path.resolve().is_relative_to(WORKFLOWS):
            continue
        body = context.read(path)
        parts = body.split("---", 2)
        metadata = dict(field_value(line) for line in parts[1].splitlines()) if len(parts) == 3 else {}
        key = metadata.get("workflow_id")
        targets = IMPLEMENTS.findall(body)
        target = VAULT / (targets[0] + ".md") if len(targets) == 1 else None
        capability_root = (VAULT / "Capability map/Capabilities").resolve()
        if not isinstance(key, str) or key not in available:
            errors.append(path.stem + " has an unknown workflow ID.")
            continue
        if key in records or key in duplicates:
            errors.append("Duplicate workflow ID: " + key)
            duplicates.add(key)
            records.pop(key, None)
            continue
        if target is None or not target.resolve().is_relative_to(capability_root) or not target.is_file():
            errors.append(path.stem + " needs one valid ontology capability.")
            continue
        order = metadata.get("workflow_order")
        records[key] = {
            "key": key, "title": path.stem, "kind": str(metadata.get("workflow_kind", "")),
            "description": str(metadata.get("workflow_summary", "")),
            "prompt": str(metadata.get("workflow_prompt", "")),
            "objective": str(metadata.get("workflow_objective", "")),
            "order": order if isinstance(order, int) else 100,
            "enabled": metadata.get("workflow_enabled") is True,
            "source": path.relative_to(VAULT).as_posix(),
            "capability": targets[0],
        }
    for missing in sorted(set(available) - set(records)):
        errors.append("Missing valid workflow record: " + missing)
    return sorted(records.values(), key=lambda row: (row["order"], row["key"])), errors


def ontology(nodes, edges, registry):
    areas = {key: {"name": data[1], "path": key, "families": [], "experts": [], "workflows": []}
             for key, data in nodes.items() if data[0] == "capability area"}
    membership = {}
    for source, destination, relation, _ in edges:
        if relation == "belongs_to" and destination in areas:
            membership.setdefault(source, set()).add(destination)
    errors = []
    for key, data in nodes.items():
        if data[0] not in {"capability", "expert blueprint"} or not key.startswith(
                ("Capability map/Capabilities/", "Capability map/Domains/")):
            continue
        owners = membership.get(key, set())
        if len(owners) != 1:
            errors.append(key + " needs exactly one primary area.")
            continue
        parent = areas[next(iter(owners))]
        parent["families" if data[0] == "capability" else "experts"].append(key)
    for row in registry:
        source = row["source"].removesuffix(".md")
        target = row["capability"]
        if not any(edge[:3] == (source, target, "implements") for edge in edges):
            errors.append(source + " has no validated implements edge.")
            continue
        owners = membership.get(target, set())
        if len(owners) == 1:
            areas[next(iter(owners))]["workflows"].append(row["key"])
    order = {key: i for i, key in enumerate(("AI", "Data", "Software", "Product", "Business"))}
    return sorted(areas.values(), key=lambda row: (order.get(row["name"], 99), row["name"])), errors


def fingerprint(nodes, edges, issues):
    raw = json.dumps([sorted(nodes.items()), sorted(edges), sorted(issues)], ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def observed_revision():
    return fingerprint(*context.collect())


def prior_state():
    return json.loads(context.read(STATE)) if STATE.is_file() else {}


def present():
    previous = prior_state()
    projection_hash = hashlib.sha256(REPORT.read_bytes()).hexdigest() if REPORT.is_file() else ""
    return {"revision": previous.get("revision", ""), "completed": previous.get("completed", ""),
            "families": previous.get("families", 0), "workflows": previous.get("workflows", 0),
            "projection_current": bool(projection_hash and projection_hash == previous.get("report_hash"))}


def run(job, available):
    steps = []

    def trace(stage, output, code=0):
        steps.append({"step": stage, "exit_code": code, "output": output})

    identifier = job["id"] + "-" + str(job["iteration"])
    trace_path = TRACES / (identifier + ".json")
    source_rev = ""

    def finish(ok, summary, artifact=None):
        record = {"run": identifier, "source_revision": source_rev, "recorded_at": datetime.now(timezone.utc).isoformat(),
                  "ok": ok, "summary": summary, "stages": steps}
        save(trace_path, json.dumps(record, indent=2, ensure_ascii=False) + "\n")
        result = {"ok": ok, "summary": summary, "steps": steps, "trace": trace_path.as_uri()}
        if artifact:
            result["artifact"] = artifact
        return result

    try:
        nodes, edges, issues = context.collect()
        source_rev = fingerprint(nodes, edges, issues)
        old = prior_state()
        trace("Read", f"{len(nodes)} nodes, {len(edges)} graph links, revision {source_rev[:12]}.")
        old_id = old.get("last_run", "")
        if isinstance(old_id, str) and re.fullmatch(r"ctl-[a-f0-9]+-[0-9]+", old_id):
            old_trace = TRACES / (old_id + ".json")
            if old_trace.is_file():
                previous = json.loads(context.read(old_trace))
                trace("Read previous trace", f"{old_id}: {previous.get('summary', '')}")
        if REPORT.exists() and not present()["projection_current"]:
            trace("Detect drift", "Coverage output is missing its verified checksum or differs from it.")
        registry, problems = workflow_registry(available)
        areas, ontology_errors = ontology(nodes, edges, registry)
        problems.extend(ontology_errors)
        problems.extend(f"{source}: unresolved {target} ({origin})" for source, target, origin in sorted(issues))
        total = sum(len(area["families"]) for area in areas)
        routed = sum(len(area["workflows"]) for area in areas)
        trace("Plan", f"Regenerate coverage from typed ownership and workflow edges. Verified coverage before this run: "
              f"{old.get('families', 0)} families, {old.get('workflows', 0)} workflows.")
        if problems:
            trace("Validate ontology", "\n".join(problems), 1)
            return finish(False, "Source relationships need review. The last verified coverage was kept.")
        trace("Validate ontology", f"{len(areas)} areas, {total} families, {routed} workflows. Each verified workflow links to one capability.")

        capture = io.StringIO()
        with redirect_stdout(capture):
            model = None
            if context.DATABASE.is_file():
                with closing(context.connection()) as db:
                    model = dict(db.execute("SELECT key,value FROM state")).get("model", "").split("@", 1)[0] or None
            revision, vectors, _, _, _ = context.refresh(model, validator=context.check)
        trace("Improve index", capture.getvalue().strip() + f"\n{vectors} local vectors.")
        if revision != source_rev or observed_revision() != source_rev:
            trace("Verify input stability", "Source changed during the run. The coverage candidate was deferred.", 1)
            return finish(False, "Coverage publication deferred because source files changed during the run.")

        for area in areas:
            for field in ("families", "experts", "workflows"):
                area[field].sort()
        payload = {"revision": source_rev, "completed": datetime.now(timezone.utc).isoformat(),
                   "families": total, "workflows": routed}
        report = [
            "---", "cssclasses: [foundry-report]",
            "coverage_json: " + json.dumps(json.dumps(areas, ensure_ascii=False), ensure_ascii=False),
            f"verified_families: {total}", f"verified_workflows: {routed}", "---", "",
            "# Vault maintenance", "", "[[Agent Foundry|Command center]] · [[Capability map/Domain capabilities|Ontology]]", "",
            f"Verified **{len(areas)} areas**, **{total} capability families**, and **{routed} workflow bindings**.", "",
            "| Area | Families | Expert blueprints | Workflows |", "| --- | ---: | ---: | ---: |",
        ]
        for area in areas:
            report.append(f"| [[{area['path']}\\|{area['name']}]] | {len(area['families'])} | "
                          f"{len(area['experts'])} | {len(area['workflows'])} |")
        report.extend(["", "## Latest cycle", "", f"- Revision: {source_rev[:12]}",
                       f"- [Open local trace]({trace_path.as_uri()})", ""])
        output = "\n".join(report)
        save(REPORT, output)
        payload["report_hash"] = hashlib.sha256(REPORT.read_bytes()).hexdigest()
        payload["last_run"] = identifier
        save(STATE, json.dumps(payload, indent=2) + "\n")
        trace("Publish", f"Verified coverage: {old.get('families', 0)} → {total} families and "
              f"{old.get('workflows', 0)} → {routed} workflows.")
        trace("Learn", "Retained the verified revision and run trace for future comparison.")
        return finish(True, f"Vault maintained. Verified {total} families and {routed} workflow bindings.",
                      "Capability map/Vault maintenance.md")
    except (ValueError, OSError, RuntimeError, sqlite3.Error) as error:
        trace("Stop", str(error), 1)
        return finish(False, "Maintenance stopped: " + str(error))
