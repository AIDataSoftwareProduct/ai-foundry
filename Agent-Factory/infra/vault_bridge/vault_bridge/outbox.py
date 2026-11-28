"""Write side, agent half: agents never write the vault; they submit envelopes.

An envelope is validated when it is built (types.py) and again when it is read
back. Each one is written as its own file with write-to-temp then os.replace,
which is atomic on Windows and POSIX, so concurrent agents need no lock and a
crash never leaves half an envelope.

    Agent-Factory/context/outbox/pending/   submitted, waiting for the materializer
    Agent-Factory/context/outbox/applied/   projected into the vault
    Agent-Factory/context/outbox/rejected/  failed validation (+ .reason.txt)
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .manifest import Manifest
from .types import Envelope, envelope_from_dict, to_dict


class Outbox:
    def __init__(self, manifest: Manifest | None = None):
        self.root = (manifest or Manifest.load()).outbox
        self.pending_dir = self.root / "pending"
        self.applied_dir = self.root / "applied"
        self.rejected_dir = self.root / "rejected"

    def submit(self, envelope: Envelope) -> Path:
        envelope_from_dict(to_dict(envelope))  # round-trip check: what we write is what we can read
        self.pending_dir.mkdir(parents=True, exist_ok=True)
        stamp = envelope.created.replace(":", "").replace("-", "").replace("+0000", "Z")
        final = self.pending_dir / f"{stamp}-{envelope.envelope_id}.json"
        temp = self.pending_dir / f".{envelope.envelope_id}.tmp"
        temp.write_text(json.dumps(to_dict(envelope), ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp, final)
        return final

    def pending(self) -> list[Path]:
        if not self.pending_dir.is_dir():
            return []
        return sorted(p for p in self.pending_dir.glob("*.json") if not p.name.startswith("."))
