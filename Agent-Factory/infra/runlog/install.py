"""Add the run-ledger hook to a Claude Code settings file (idempotent).

Merges SessionEnd and SubagentStop entries that call hook.py into the
settings file's "hooks" block, keeping everything already there. The command
uses absolute paths to this Python and to hook.py, so it works whichever folder
Claude Code is opened in (repo or vault root).

Usage:
    python infra/runlog/install.py                       # <repo>/.claude/settings.local.json
    python infra/runlog/install.py --settings ../.claude/settings.local.json
    python infra/runlog/install.py --dry-run             # print the result, write nothing
    python infra/runlog/install.py --remove              # take the hook out again
Stdlib only.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
HOOK = HERE / "hook.py"
EVENTS = ("SessionEnd", "SubagentStop")
MARK = "infra/runlog/hook.py"


def command() -> str:
    py = Path(sys.executable).as_posix()
    return f'"{py}" "{HOOK.as_posix()}"'


def is_ours(entry: dict) -> bool:
    return any(MARK in h.get("command", "") for h in entry.get("hooks", []))


def merge(settings: dict, remove: bool) -> dict:
    hooks = settings.setdefault("hooks", {})
    for event in EVENTS:
        entries = [e for e in hooks.get(event, []) if not is_ours(e)]
        if not remove:
            entries.append({"hooks": [{"type": "command", "command": command(), "timeout": 30}]})
        if entries:
            hooks[event] = entries
        else:
            hooks.pop(event, None)
    if not hooks:
        settings.pop("hooks")
    return settings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--settings", default=str(REPO / ".claude" / "settings.local.json"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--remove", action="store_true")
    args = ap.parse_args()
    path = Path(args.settings).resolve()
    current = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    updated = merge(current, args.remove)
    text = json.dumps(updated, indent=2) + "\n"
    if args.dry_run:
        print(text)
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"{'removed from' if args.remove else 'installed in'} {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
