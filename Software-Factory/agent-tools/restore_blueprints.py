"""One-off: restore v1 specs from the archive as renamed blueprints.

Copies (never moves) files from Knowledge-Factory/5-Archive/Agentic-OS-v1 into
blueprints/, renaming only vocabulary (agent names, Monarch/Kingdom framing).
Content, research and design are kept. Prints a substitution report.
Usage: uv run python Software-Factory/agent-tools/restore_blueprints.py  (stdlib only)
"""
from __future__ import annotations
import re, shutil, sys, collections
from pathlib import Path

FACTORY = Path(__file__).resolve().parents[2]
REPO = FACTORY / "Agent-Factory"
ARCH = FACTORY / "Knowledge-Factory" / "5-Archive" / "Agentic-OS-v1"
TEXT = {".md", ".yaml", ".yml", ".json", ".jsonl", ".toml", ".txt"}

# (source relative to archive, destination relative to repo). Directories copy recursively.
MAP = [
    ("KC2/agent.md", "blueprints/architect/SPEC.md"),
    ("KC2/EVALS.md", "blueprints/architect/EVALS.md"),
    ("KC2/VERSIONING.md", "blueprints/architect/VERSIONING.md"),
    ("KC2/CHANGELOG.md", "blueprints/architect/CHANGELOG-v1.md"),
    ("KC2/ROADMAP.md", "blueprints/architect/ROADMAP-v1.md"),
    ("KC2/RUN_TRACE_TEMPLATE.md", "blueprints/architect/RUN_TRACE_TEMPLATE.md"),
    ("KC2/context/CHANGE_PROTOCOL.md", "blueprints/architect/CHANGE_PROTOCOL.md"),
    ("KC2/context/001_state_of_kingdom_master_plan_v1.md", "blueprints/architect/master-plan-v1.md"),
    ("KC2/context/library", "blueprints/architect/library"),
    ("KC2/context/portfolio", "blueprints/architect/portfolio"),
    ("KC2/context/evals", "blueprints/architect/evals-v1"),
    ("KC2/context/decisions", "context/decisions-v1"),
    (".claude/agents/kc-ii.md", "blueprints/architect/runtime-prompt-v1.md"),
    ("Dex/agent_court.md", "blueprints/librarian/SPEC.md"),
    ("Dex/AGENT.md", "blueprints/librarian/OVERVIEW.md"),
    ("Dex/README.md", "blueprints/librarian/README-v1.md"),
    ("Dex/COMMANDS.md", "blueprints/librarian/COMMANDS-v1.md"),
    ("Dex/VERSIONING.md", "blueprints/librarian/VERSIONING.md"),
    ("Dex/CHANGELOG_court.md", "blueprints/librarian/CHANGELOG-v1.md"),
    ("Dex/agents", "blueprints/librarian/roles"),
    ("Dex/docs/ARCHITECTURE.md", "blueprints/librarian/docs/ARCHITECTURE.md"),
    ("Dex/docs/BOARDS.md", "blueprints/librarian/docs/BOARDS.md"),
    ("Dex/docs/DECISIONS.md", "blueprints/librarian/docs/DECISIONS.md"),
    ("Dex/docs/EVALS.md", "blueprints/librarian/docs/EVALS.md"),
    ("Dex/docs/QUALITY.md", "blueprints/librarian/docs/QUALITY.md"),
    ("Dex/docs/STACK.md", "blueprints/librarian/docs/STACK.md"),
    ("Dex/docs/ROADMAP.md", "blueprints/librarian/ROADMAP-v1.md"),
    ("Dex/docs/CHANGELOG.md", "blueprints/librarian/docs/CHANGELOG-v1.md"),
    ("Dex/docs/test-cases", "blueprints/librarian/docs/test-cases"),
    ("Dex/data/001_minimum_reknight_pilot.md", "blueprints/librarian/pilots/001-minimum-rebuild-pilot.md"),
    ("Dex/data/002_retrieval_context_pack_pilot.md", "blueprints/librarian/pilots/002-retrieval-context-pack-pilot.md"),
    ("Dex/repo/docs/methodology.md", "blueprints/librarian/docs/methodology.md"),
    ("infra/retrieval", "blueprints/librarian/contracts"),
    (".claude/agents/dex.md", "blueprints/librarian/runtime-prompt-v1.md"),
    ("Ark/agent.md", "blueprints/agent-builder/SPEC.md"),
    ("Ark/VERSIONING.md", "blueprints/agent-builder/VERSIONING.md"),
    ("Ark/CHANGELOG.md", "blueprints/agent-builder/CHANGELOG-v1.md"),
    ("Ark/ROADMAP.md", "blueprints/agent-builder/ROADMAP-v1.md"),
    ("Ark/00_playbook", "blueprints/agent-builder/playbook"),
    ("Ark/01_registry", "blueprints/agent-builder/registry"),
    ("Ark/03_prompts", "blueprints/agent-builder/prompts"),
    ("Ark/04_tools", "blueprints/agent-builder/tools"),
    ("Ark/05_evals", "blueprints/agent-builder/evals-v1"),
    ("Ark/06_patches", "blueprints/agent-builder/patches"),
    ("Ark/07_logs", "blueprints/agent-builder/logs-v1"),
    ("Ark/context/memory.md", "blueprints/agent-builder/memory-v1.md"),
    (".claude/agents/ark.md", "blueprints/agent-builder/runtime-prompt-v1.md"),
    ("Helm/AGENT.md", "blueprints/observability/SPEC.md"),
    ("Helm/README.md", "blueprints/observability/README-v1.md"),
    ("Helm/VERSIONING.md", "blueprints/observability/VERSIONING.md"),
    ("Helm/CHANGELOG.md", "blueprints/observability/CHANGELOG-v1.md"),
    ("Helm/ROADMAP.md", "blueprints/observability/ROADMAP-v1.md"),
    ("MONARCH.md", "OWNER_PROFILE.md"),
    ("ROSTER.md", "blueprints/ROSTER-v1.md"),
    ("ROADMAP.md", "blueprints/SYSTEM-ROADMAP-v1.md"),
    ("WORKFLOWS.md", "blueprints/WORKFLOWS.md"),
    ("AGENT_SPEC_TEMPLATE.md", "blueprints/AGENT_SPEC_TEMPLATE.md"),
]

# Ordered: IDs and paths first, then names, then framing words.
RULES = [
    (r"KC2-DEC-", "ARCH-DEC-"), (r"KC2-RUN-", "ARCH-RUN-"), (r"KINGDOM-DEC-", "SYS-DEC-"),
    (r"ARK-PATCH-KC2", "BUILDER-PATCH-ARCH"), (r"ARK-RUN-", "BUILDER-RUN-"), (r"ARK-EVAL-", "BUILDER-EVAL-"),
    (r"ark_golden_001_audit_kc2", "builder_golden_001_audit_architect"), (r"ark_", "builder_"),
    (r"KC2/agent\.md", "blueprints/architect/SPEC.md"), (r"Dex/agent_court\.md", "blueprints/librarian/SPEC.md"),
    (r"Ark/agent\.md", "blueprints/agent-builder/SPEC.md"), (r"Helm/AGENT\.md", "blueprints/observability/SPEC.md"),
    (r"KC2/context/", "context/"), (r"\bKC2/", "blueprints/architect/"), (r"\bDex/", "librarian/"),
    (r"\bArk/", "blueprints/agent-builder/"), (r"\bHelm/", "blueprints/observability/"), (r"\bedge/", "local-llm-harness/"),
    (r"MONARCH\.md", "OWNER_PROFILE.md"), (r"\[\[MONARCH\]\]", "[[OWNER_PROFILE]]"), (r"\bMONARCH\b", "OWNER PROFILE"),
    (r"\bKC-II\b|\bKC-2\b|\bKC2\b|\bkc-ii\b|\bkc2\b", "architect"),
    (r"\bdex_(\w+)", r"librarian_\1"), (r"\bDEX\b|\bDex\b", "librarian"), (r"\bdex\.db\b", "knowledge.db"), (r"\bdex\b", "librarian"),
    (r"\bARK\b|\bArk\b|\bark\b", "agent-builder"), (r"\bHelm\b|\bhelm\b", "observability"),
    (r"\bEDGE\b", "local-llm-harness"),
    (r"\bThe Mind\b", "Planning"), (r"\bThe Keeper\b|\bThe Memory\b", "Knowledge"), (r"\bAgent Forge\b", "Agent Building"),
    (r"\bThe Senses\b", "Observability"), (r"\bThe Maker\b", "Building"),
    (r"\bthe Monarch\b", "the owner"), (r"\bThe Monarch\b", "The owner"), (r"\bMonarch\b|\bmonarch\b", "owner"),
    (r"\bKingdom\b|\bkingdom\b", "system"), (r"\bCourt\b", "Team"), (r"\bcourt\b", "team"),
    (r"\bre-knight\w*|\breknight\w*", "rebuild"), (r"\bVinci\b", "librarian_ingest"), (r"\bDante\b", "librarian_chronicle"),
    (r"\bSenku\b", "agent-builder"), (r"\bFounding (Four|Three)\b", r"core \1"), (r"\bfiefs\b", "project repos"), (r"\bfief\b", "project repo"),
]
COMPILED = [(re.compile(p), r) for p, r in RULES]

def rename_text(s: str, counts: collections.Counter) -> str:
    for rx, rep in COMPILED:
        s, n = rx.subn(rep, s)
        if n: counts[rx.pattern] += n
    return s

def copy_one(src: Path, dst: Path, counts) -> int:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() in TEXT:
        dst.write_text(rename_text(src.read_text(encoding="utf-8", errors="replace"), counts), encoding="utf-8")
    else:
        shutil.copy2(src, dst)
    return 1

def main() -> int:
    counts: collections.Counter = collections.Counter(); n = 0
    for s, d in MAP:
        src, dst = ARCH / s, REPO / d
        if not src.exists():
            print("MISSING", s); continue
        if dst.exists():
            print("SKIP exists", d); continue
        if src.is_dir():
            for f in src.rglob("*"):
                if f.is_file(): n += copy_one(f, dst / f.relative_to(src), counts)
        else:
            n += copy_one(src, dst, counts)
    for spec, old in [("architect", "KC-II"), ("librarian", "Dex"), ("agent-builder", "ARK"), ("observability", "Helm")]:
        p = REPO / "blueprints" / spec / "SPEC.md"
        p.write_text(f"> **status: blueprint (level 1 of 4)**. Design input, not a running agent. Renamed from v1 \"{old}\" on 2026-11-23; original in `Knowledge-Factory/5-Archive/Agentic-OS-v1/`. See `LIFECYCLE.md`.\n\n" + p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"files restored: {n}")
    for pat, c in counts.most_common(): print(f"{c:6}  {pat}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
