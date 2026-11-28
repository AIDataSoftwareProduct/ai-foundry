"""Refresh the local Obsidian index from Agentic Project OS decision logs."""

import json
import re
from datetime import date
from pathlib import Path


FACTORY_ROOT = Path(__file__).resolve().parents[2]  # Factory/Software-Factory/vault-tools/this.py
VAULT = FACTORY_ROOT / "Foundry" / "Command center"
CONTEXT = FACTORY_ROOT / "Agent-Factory" / "context"
SOURCES = (
    ("historical", "decisions-v1/DECISION_LOG.jsonl", "decisions-v1/DECISION_LOG.md"),
    ("current", "decisions.jsonl", "DECISIONS.md"),
)


def load_cards():
    records = {}
    for scope, events, markdown in SOURCES:
        log = CONTEXT / events
        for line in log.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            decision_id = event["decision_id"]
            if not re.fullmatch(r"[A-Z0-9]+-DEC-\d{8}-\d+", decision_id):
                raise ValueError(f"Invalid decision ID in {log}: {decision_id!r}")
            previous = records.get(decision_id, ({}, "", log, log))[0]
            records[decision_id] = (previous | event, scope, CONTEXT / markdown, log)
    return {decision_id: render(*record) for decision_id, record in records.items()}


def render(entry, scope, markdown, log):
    summary = " ".join((entry.get("decision") or entry["title"]).split())
    if len(summary) > 150:
        summary = summary[:147].rsplit(" ", 1)[0] + "…"
    fields = {
        "decision_id": entry["decision_id"],
        "status": entry.get("status") or "recorded",
        "summary": summary,
        "source_scope": scope,
        "decision_title": entry["title"],
    }
    metadata = "\n".join(
        f"{key}: {json.dumps(value, ensure_ascii=False)}"
        for key, value in fields.items()
    )
    recorded = date.fromisoformat(entry["date"]).isoformat()
    return (
        f"---\n{metadata}\nrecorded: {recorded}\n---\n\n"
        f"# {entry['title']}\n\n{entry.get('decision') or ''}\n\n"
        f"[Source decision log]({markdown.as_uri()}) · [Source event log]({log.as_uri()})\n"
    )


def main():
    cards = load_cards()
    folder = VAULT / "Decisions" / "Imported"
    folder.mkdir(parents=True, exist_ok=True)
    updated = 0
    for decision_id, content in cards.items():
        path = folder / f"{decision_id}.md"
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        pending = path.with_suffix(".tmp")
        pending.write_text(content, encoding="utf-8")
        pending.replace(path)
        updated += 1
    print(f"{len(cards)} decisions indexed, {updated} cards updated.")


if __name__ == "__main__":
    main()
