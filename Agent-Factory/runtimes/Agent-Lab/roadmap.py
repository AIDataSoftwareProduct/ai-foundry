"""Agent Lab system roadmap records and readiness gates."""

import json
from uuid import uuid4

SCHEMA = """
CREATE TABLE IF NOT EXISTS roadmap_items (
    id TEXT PRIMARY KEY, body TEXT NOT NULL, phase TEXT NOT NULL,
    revision INTEGER NOT NULL, updated TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS roadmap_events (
    seq INTEGER PRIMARY KEY, item TEXT NOT NULL REFERENCES roadmap_items(id),
    revision INTEGER NOT NULL, action TEXT NOT NULL, detail TEXT NOT NULL, recorded TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS roadmap_runs (
    run TEXT PRIMARY KEY REFERENCES jobs(id), item TEXT NOT NULL REFERENCES roadmap_items(id)
);
"""

SEEDS = (
    ("LAB-001", {
        "title": "Resumable research runs",
        "capability": "Capability map/Capabilities/AI/Context and Harness Engineering",
        "current": "The harness logs runs and calls. Pipeline outputs live in an in-memory context and there is no entry point that resumes a run at its next committed step.",
        "planned": "Prove one local research-to-decision run can stop after gathering evidence, resume in a fresh process, and produce one reviewed artifact.",
        "future": "Reusable durable stages, bounded retries, evidence-linked decisions, and replayable audit trails across workflows.",
        "question": "What run state, source provenance, next action and acceptance checks must a local research harness persist to safely resume after an interruption?",
        "source": "Actions/Tasks/Define resumable agent run state",
    }),
    ("LAB-002", {
        "title": "Canonical decision handoff",
        "capability": "Capability map/Capabilities/Business/Research and Decision Support",
        "current": "Agent Lab logs decisions in its run store and publishes vault notes. Agent OS startup reads the canonical Agent-Factory context log.",
        "planned": "Define one authorized publishing path and verify that the next agent can cite the same decision and evidence.",
        "future": "Approval produces a durable decision reference that projects, agents and the vault can all resolve.",
        "question": "How can Agent Lab publish an owner-approved OS decision into the canonical context without duplicate authority or lost provenance?",
        "source": "Capability map/Factory self-assessment",
    }),
    ("LAB-003", {
        "title": "Independent retrieval and citation evaluation",
        "capability": "Capability map/Capabilities/AI/AI Evaluation and Reliability",
        "current": "The local suites cover known retrieval and graph cases. The librarian corpus remains limited and independent query labels are pending.",
        "planned": "Score real queries across all five capability areas using separately labeled sources, including cases where the correct answer is abstention.",
        "future": "New sources and retrieval changes can be compared against a stable, independent evaluation before promotion.",
        "question": "How should we label held-out retrieval and citation cases across AI, Data, Software, Product and Business?",
        "source": "Capability map/Latest factory audit",
    }),
)

FIELDS = ("title", "capability", "current", "planned", "future", "question", "source")
STATE_LABELS = {"current": "Current state", "planned": "Planned outcome", "future": "Future capability"}
PLAN_FIELDS = ("evidence", "files", "steps", "acceptance")
PHASES = ("discovery", "research", "evidence ready", "plan review", "development ready")


def text(payload, key, limit=1600):
    value = payload.get(key, "")
    if not isinstance(value, str):
        raise ValueError(key + " must be text.")
    return value.strip()[:limit]


def entries(payload, key):
    values = payload.get(key, [])
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise ValueError(key + " must be a list of lines.")
    return [value.strip()[:1600] for value in values[:20] if value.strip()]


def log(db, identifier, revision, action, detail, now):
    db.execute("INSERT INTO roadmap_events(item,revision,action,detail,recorded) VALUES (?,?,?,?,?)",
               (identifier, revision, action, json.dumps(detail, ensure_ascii=False), now))


def initialize(db, now):
    with db:
        for identifier, body in SEEDS:
            row = db.execute("INSERT OR IGNORE INTO roadmap_items VALUES (?,?,?,?,?)",
                             (identifier, json.dumps(body), "discovery", 1, now))
            if row.rowcount:
                log(db, identifier, 1, "idea captured", {"source": body["source"]}, now)


def get(db, identifier):
    item = db.execute("SELECT * FROM roadmap_items WHERE id=?", (identifier,)).fetchone()
    if not item:
        raise ValueError("This roadmap item was not found.")
    return dict(item) | json.loads(item["body"])


def event_readout(row):
    detail = json.loads(row["detail"])
    return {"revision": row["revision"], "action": row["action"], "recorded": row["recorded"],
            "note": detail.get("note", ""), "changes": detail.get("changes", {})}


def list_items(db):
    rows = []
    for row in db.execute("SELECT id FROM roadmap_items ORDER BY updated DESC,id"):
        item = get(db, row["id"])
        item.pop("body")
        item["history"] = [
            event_readout(event)
            for event in db.execute("SELECT * FROM roadmap_events WHERE item=? ORDER BY seq DESC LIMIT 8", (row["id"],))
        ]
        item["research_runs"] = []
        for run in db.execute("""
            SELECT j.id,j.state,j.result FROM roadmap_runs r JOIN jobs j ON j.id=r.run
            WHERE r.item=? ORDER BY j.created DESC,j.id DESC LIMIT 4
        """, (row["id"],)):
            result = json.loads(run["result"]) if run["result"] else {}
            item["research_runs"].append({"id": run["id"], "state": run["state"],
                                          "summary": result.get("summary", ""),
                                          "evidence": result.get("evidence", []),
                                          "brief": result.get("brief", "")})
        rows.append(item)
    return rows


def latest_body(item):
    return json.loads(item["body"])


def check_revision(item, payload):
    if payload.get("revision") != item["revision"]:
        raise ValueError("The item has changed. Refresh the Roadmap before saving.")


def save(db, item, body, phase, action, detail, now):
    revision = item["revision"] + 1
    db.execute("UPDATE roadmap_items SET body=?,phase=?,revision=?,updated=? WHERE id=?",
               (json.dumps(body, ensure_ascii=False), phase, revision, now, item["id"]))
    log(db, item["id"], revision, action, detail, now)


def change(db, action, identifier, payload, now):
    if action == "roadmap-add":
        body = {key: text(payload, key) for key in FIELDS}
        if not all(body[key] for key in FIELDS):
            raise ValueError("Fill in the title, capability, states, research question and source.")
        identifier = "LAB-" + uuid4().hex[:6].upper()
        db.execute("INSERT INTO roadmap_items VALUES (?,?,?,?,?)",
                   (identifier, json.dumps(body, ensure_ascii=False), "discovery", 1, now))
        log(db, identifier, 1, "idea captured", {"source": body["source"]}, now)
        return
    item = get(db, identifier)
    check_revision(item, payload)
    body = latest_body(item)
    if action == "roadmap-edit":
        new = {key: text(payload, key) for key in FIELDS}
        if not all(new.values()):
            raise ValueError("Fill in all discovery fields.")
        if new != {key: body[key] for key in FIELDS}:
            changes = {label: {"before": body[key], "after": new[key]}
                       for key, label in STATE_LABELS.items() if body[key] != new[key]}
            save(db, item, new, "discovery", "scope revised", {"previous": body, "changes": changes}, now)
        return
    if action == "roadmap-plan":
        plan = {key: entries(payload, key) for key in PLAN_FIELDS}
        plan["outcome"] = text(payload, "outcome")
        plan["rollback"] = text(payload, "rollback")
        plan["artifact"] = text(payload, "artifact")
        if not all(plan[key] for key in (*PLAN_FIELDS, "outcome", "rollback")):
            raise ValueError("A plan needs evidence, a measurable outcome, files, steps, acceptance checks and rollback.")
        body["plan"] = plan
        save(db, item, body, "plan review", "plan submitted", {"plan": plan}, now)
        return
    if item["phase"] != "plan review":
        raise ValueError("Submit an implementation plan for review first.")
    note = text(payload, "note")
    if not note:
        raise ValueError("Record a rationale for this review.")
    phase, event = ("development ready", "framing and plan approved") if action == "roadmap-approve" else ("evidence ready", "plan changes requested")
    save(db, item, body, phase, event, {"note": note, "reviewed_revision": item["revision"]}, now)


def attach(db, item, run_id, now):
    db.execute("INSERT INTO roadmap_runs VALUES (?,?)", (run_id, item["id"]))
    if item["phase"] == "discovery":
        save(db, item, latest_body(item), "research", "research started", {"run": run_id}, now)
    else:
        log(db, item["id"], item["revision"], "research started", {"run": run_id}, now)


def close_research(db, run_id, result, now):
    row = db.execute("SELECT item FROM roadmap_runs WHERE run=?", (run_id,)).fetchone()
    if row is None:
        return
    item = get(db, row["item"])
    if result.get("ok") and result.get("evidence") and item["phase"] == "research":
        save(db, item, latest_body(item), "evidence ready", "evidence attached", {"run": run_id}, now)
    else:
        log(db, item["id"], item["revision"], "research result", {"run": run_id, "note": result["summary"]}, now)
