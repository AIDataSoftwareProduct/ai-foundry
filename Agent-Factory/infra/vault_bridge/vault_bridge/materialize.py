"""Write side, vault half: the single writer that turns envelopes into vault notes.

This is how agent work updates the Knowledge Factory without agents touching it:

    agent --Envelope--> outbox/pending --materializer--> Knowledge Factory/{Inbox/Proposed,Runs}
                                                        --> context_index refresh (keyword only)

Rules it enforces (from AGENTS.md and LIFECYCLE.md):
- Proposals land in the review queue (Inbox/Proposed) with status "proposed".
  Nothing is promoted to Notes or Decisions without the owner.
- Typed relations are written only when the target node exists, so a proposal
  cannot create unresolved-link findings or invent edges.
- Agent text is data. Relation-shaped lines inside a body are defused so they
  cannot inject typed edges into the graph.
- Never overwrite, never delete. Re-applying the same envelope is a no-op.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .manifest import Manifest
from .outbox import Outbox
from .types import (BridgeError, DecisionProposal, Envelope, NoteProposal, RunRecord, SourceRef,
                    envelope_from_dict)

_TYPED_LINE = re.compile(r"^(\s*-\s*[a-z][a-z0-9_]*)::(\s*\[\[)", re.M)


@dataclass
class ApplyReport:
    applied: list[tuple[str, str]] = field(default_factory=list)   # (envelope_id, vault path)
    skipped: list[tuple[str, str]] = field(default_factory=list)   # already applied
    rejected: list[tuple[str, str]] = field(default_factory=list)  # (file, reason)
    refreshed: str | None = None


def _q(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _slug(text: str, limit: int = 60) -> str:
    slug = re.sub(r"[^A-Za-z0-9 ._-]+", "", text).strip().replace("  ", " ")
    return (slug[:limit].rstrip(" .") or "untitled")


def _defuse(body: str) -> str:
    return _TYPED_LINE.sub(r"\1:\2", body)


def _refs(refs: tuple[SourceRef, ...]) -> list[str]:
    return [f"- `{r.ref}`" + (f" § {r.anchor}" if r.anchor else "") for r in refs]


def _frontmatter(env: Envelope, extra: dict[str, str]) -> list[str]:
    lines = ["---"]
    for key, value in extra.items():
        lines.append(f"{key}: {value}")
    lines += [f"proposed_by: {_q(env.from_agent)}", f"run_id: {_q(env.run_id)}",
              f"envelope_id: {env.envelope_id}", f"recorded: {env.created[:10]}", "---", ""]
    return lines


def _relations(note: NoteProposal, nodes: set[str] | None) -> tuple[list[str], list[str]]:
    kept, dropped = [], []
    for rel in note.relations:
        if nodes is not None and rel.target in nodes:
            kept.append(f"- {rel.relation}:: [[{rel.target}]]")
        else:
            dropped.append(f"- {rel.relation} → {rel.target} (not in the graph; not linked)")
    return kept, dropped


def render(env: Envelope, nodes: set[str] | None) -> tuple[str, str]:
    """Return (vault-relative folder key, markdown) for one envelope."""
    p = env.payload
    if isinstance(p, NoteProposal):
        kept, dropped = _relations(p, nodes)
        lines = _frontmatter(env, {"status": '"proposed"', "summary": _q(p.summary)})
        lines += [f"# {p.title}", "", "> Proposed by an agent. Review, then move to `Knowledge-Factory/3-Resources/Notes` or reject.", "",
                  "## Summary", "", p.summary, "", "## Body", "", _defuse(p.body_md).strip() or "_(empty)_", ""]
        if p.claims:
            lines += ["## Claims", "", "| claim | kind | confidence | source |", "|---|---|---|---|"]
            for c in p.claims:
                cell = c.text.replace("|", "\\|").replace("\n", " ")
                src = c.source.ref + (f" § {c.source.anchor}" if c.source.anchor else "")
                lines.append(f"| {cell} | {c.kind} | {c.confidence:.2f} | `{src}` |")
            lines.append("")
        lines += ["## Sources", "", *_refs(p.sources), ""]
        if dropped:
            lines += ["## Unlinked relations", "", *dropped, ""]
        lines += kept
        return "proposals", "\n".join(lines).rstrip() + "\n"
    if isinstance(p, RunRecord):
        lines = _frontmatter(env, {"agent": _q(p.agent), "status": _q(p.status), "summary": _q(p.summary)})
        lines += [f"# {p.run_id} — {p.agent}", "", "## Result and measurements", "", p.summary, ""]
        if p.metrics:
            lines += ["| metric | value |", "|---|---|", *[f"| {k} | {v} |" for k, v in sorted(p.metrics.items())], ""]
        if p.evidence:
            lines += ["## Evidence", "", *_refs(p.evidence), ""]
        agent_node = f"Agents/{p.agent}"
        if nodes is not None and agent_node in nodes:
            lines.append(f"- performed_by:: [[{agent_node}]]")
        return "runs", "\n".join(lines).rstrip() + "\n"
    if isinstance(p, DecisionProposal):
        lines = _frontmatter(env, {"decision_id": p.decision_id, "decision_title": _q(p.title),
                                   "status": '"proposed"', "summary": _q(p.decision[:200])})
        lines += [f"# {p.title}", "", "> Proposed decision. The owner records it in `Agent-Factory/context` if approved.", "",
                  "## Context", "", _defuse(p.context), "", "## Decision and rationale", "", _defuse(p.decision), "",
                  "## Alternatives and consequences", "", _defuse(p.alternatives) or "_(none given)_", "",
                  "## Evidence", "", *_refs(p.evidence), "", "## Revisit trigger", "", _defuse(p.revisit) or "_(none given)_"]
        return "proposals", "\n".join(lines).rstrip() + "\n"
    raise BridgeError(f"unsupported payload {type(p).__name__}")


def _target(manifest: Manifest, env: Envelope, folder: str) -> Path:
    p = env.payload
    base = manifest.proposals if folder == "proposals" else manifest.runs
    name = {NoteProposal: lambda: p.title, RunRecord: lambda: p.run_id,
            DecisionProposal: lambda: f"{p.decision_id} {p.title}"}[type(p)]()
    return base / f"{_slug(name)}.md"


def _already(path: Path, env: Envelope) -> bool:
    return path.is_file() and f"envelope_id: {env.envelope_id}" in path.read_text(encoding="utf-8-sig")[:2000]


def _write_new(path: Path, text: str, env: Envelope) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    candidate = path
    if candidate.exists():
        candidate = path.with_name(f"{path.stem} ({env.envelope_id[:8]}){path.suffix}")
    temp = candidate.with_name(f".{env.envelope_id}.tmp")
    temp.write_text(text, encoding="utf-8")
    os.replace(temp, candidate)
    return candidate


def apply_pending(manifest: Manifest | None = None, *, nodes: set[str] | None = None,
                  dry_run: bool = False, refresh: bool = False) -> ApplyReport:
    """Project every pending envelope into the vault. Safe to run repeatedly."""
    manifest = manifest or Manifest.load()
    outbox = Outbox(manifest)
    if nodes is None:
        try:
            from .reader import VaultReader
            nodes = VaultReader(manifest).node_ids()
        except (FileNotFoundError, OSError):
            nodes = None  # no graph yet: write no typed relations at all
    report = ApplyReport()
    for file in outbox.pending():
        try:
            env = envelope_from_dict(json.loads(file.read_text(encoding="utf-8")))
            folder, text = render(env, nodes)
            target = _target(manifest, env, folder)
        except (BridgeError, ValueError, KeyError, TypeError) as error:
            report.rejected.append((file.name, str(error)))
            if not dry_run:
                outbox.rejected_dir.mkdir(parents=True, exist_ok=True)
                os.replace(file, outbox.rejected_dir / file.name)
                (outbox.rejected_dir / (file.stem + ".reason.txt")).write_text(str(error), encoding="utf-8")
            continue
        existing = [t for t in (target, *target.parent.glob(f"{target.stem} (*){target.suffix}"))
                    if _already(t, env)]
        if existing:
            report.skipped.append((env.envelope_id, existing[0].relative_to(manifest.root).as_posix()))
        elif dry_run:
            report.applied.append((env.envelope_id, target.relative_to(manifest.root).as_posix()))
            continue
        else:
            written = _write_new(target, text, env)
            report.applied.append((env.envelope_id, written.relative_to(manifest.root).as_posix()))
        if not dry_run:
            outbox.applied_dir.mkdir(parents=True, exist_ok=True)
            os.replace(file, outbox.applied_dir / file.name)
    if refresh and report.applied and not dry_run:
        # context_index drops every vector on a refresh without --model, so keep the
        # model the index was last built with (same rule as foundry_control.audit).
        args = ["refresh"]
        try:
            from .reader import connect_ro
            from contextlib import closing
            with closing(connect_ro(manifest.index("graph").db)) as con:
                row = con.execute("SELECT value FROM state WHERE key='model'").fetchone()
            if row and row[0]:
                args += ["--model", row[0].split("@", 1)[0]]
        except (FileNotFoundError, OSError, Exception):  # no index or no state table yet
            pass
        proc = subprocess.run([sys.executable, str(manifest.refresh_script), *args],
                              cwd=manifest.root, capture_output=True, text=True, timeout=120,
                              env={**os.environ, "PYTHONUTF8": "1"})
        report.refreshed = "ok" if proc.returncode == 0 else (proc.stdout + proc.stderr).strip()[-500:]
    return report
