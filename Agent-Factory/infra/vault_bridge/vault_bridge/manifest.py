"""Where the two sections of the vault live.

The bridge never hard-codes a path outside this file. Folders can move (for
example librarian's corpus moving to Knowledge-Factory/3-Resources/Notes, AGENTS.md "Phase 2") by
editing `vault.json` at the Factory root, with no change to agents.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

MANIFEST_NAME = "vault.json"

DEFAULT: dict[str, Any] = {
    "schema_version": 1,
    "sections": {
        "knowledge": {
            "about": "Knowledge Factory: what is known. Markdown is the source of truth; SQLite files are rebuildable projections.",
            "sources": ["Foundry/Command center", "Agent-Factory/agents/librarian/data", "Knowledge-Factory/3-Resources/Notes"],
            "indexes": {
                "graph": {
                    "db": "Software-Factory/vault-tools/.context/index.sqlite3",
                    "module": "Software-Factory/vault-tools/context_index.py",
                    "sources": ["Foundry/Command center", "Agent-Factory/context"],
                },
                "kb": {
                    "db": "Agent-Factory/agents/librarian/data/knowledge.db",
                    "module": "Agent-Factory/agents/librarian/scripts/search.py",
                    "sources": ["Agent-Factory/agents/librarian/data"],
                },
            },
            "proposals": "Foundry/Command center/Inbox/Proposed",
            "runs": "Foundry/Command center/Runs",
            "refresh": "Software-Factory/vault-tools/context_index.py",
        },
        "agents": {
            "about": "Agent Factory: who acts and how. Definitions, blueprints, decisions, runs, evals and control state.",
            "root": "Agent-Factory",
            "outbox": "Agent-Factory/context/outbox",
        },
    },
}


def find_root(start: Path | None = None) -> Path:
    """The Factory root: $KF_ROOT, else the first parent holding factory.json, or AGENTS.md and Agent-Factory/."""
    env = os.environ.get("KF_ROOT")
    if env:
        return Path(env).resolve()
    here = (start or Path(__file__)).resolve()
    for folder in (here, *here.parents):
        if (folder / "factory.json").is_file() or ((folder / "AGENTS.md").is_file() and (folder / "Agent-Factory").is_dir()):
            return folder
    raise FileNotFoundError("Factory root not found; set KF_ROOT.")


@dataclass(frozen=True)
class IndexSpec:
    name: str
    db: Path
    module: Path
    sources: tuple[Path, ...]


@dataclass(frozen=True)
class Manifest:
    root: Path
    raw: Mapping[str, Any]

    @classmethod
    def load(cls, root: Path | None = None) -> "Manifest":
        root = (root or find_root()).resolve()
        path = root / MANIFEST_NAME
        raw = json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else DEFAULT
        return cls(root=root, raw=raw)

    def _path(self, relative: str) -> Path:
        path = (self.root / relative).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError(f"manifest path escapes the Factory root: {relative}")
        return path

    @property
    def knowledge(self) -> Mapping[str, Any]:
        return self.raw["sections"]["knowledge"]

    @property
    def agents(self) -> Mapping[str, Any]:
        return self.raw["sections"]["agents"]

    def index(self, name: str) -> IndexSpec:
        spec = self.knowledge["indexes"][name]
        return IndexSpec(name=name, db=self._path(spec["db"]), module=self._path(spec["module"]),
                         sources=tuple(self._path(s) for s in spec.get("sources", ())))

    @property
    def proposals(self) -> Path:
        return self._path(self.knowledge["proposals"])

    @property
    def runs(self) -> Path:
        return self._path(self.knowledge["runs"])

    @property
    def refresh_script(self) -> Path:
        return self._path(self.knowledge["refresh"])

    @property
    def vault(self) -> Path:
        """The Obsidian vault folder (parent of proposals/runs)."""
        return self.runs.parent

    @property
    def outbox(self) -> Path:
        return self._path(self.agents["outbox"])
