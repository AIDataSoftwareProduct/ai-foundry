"""Read side of the bridge: typed, read-only, model-free.

Guarantees, each covered by a test:
1. Read-only. Every index is opened with SQLite `mode=ro`; the bridge cannot
   change the vault through a read.
2. No model or network on the read path. The bridge never embeds, never calls
   Ollama, never imports a model SDK. Semantic search uses a vector the agent
   already computed; with no vector it is keyword search, and it says so.
3. One ranking for both indexes. The vault graph (context_index) and the
   librarian corpus are fused with reciprocal rank fusion, so agents ask one
   question instead of knowing which store holds the answer.
4. No duplicated retrieval logic. Ranking inside each index is the owner's tuned
   code (context_index.search with KF-DEC-20261126-001 routing; librarian
   retrieve_scored with LIB-007 BM25 and LIB-003 abstain), loaded in-process.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sqlite3
import sys
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from types import ModuleType
from typing import Iterable

from .manifest import IndexSpec, Manifest
from .types import (BridgeError, ContextPacket, Hit, IndexStatus, Neighbor, Provenance,
                    SearchMode, SearchQuery, SearchResult)

STALE_GRACE_S = 30
RRF_K = 60  # Cormack, Clarke & Buettcher (SIGIR 2009); robust default across collections
_MODULES: dict[Path, ModuleType] = {}


def connect_ro(db: Path) -> sqlite3.Connection:
    if not db.is_file():
        raise FileNotFoundError(f"index not built: {db}")
    con = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    con.row_factory = sqlite3.Row
    return con


def load_module(path: Path, name: str) -> ModuleType:
    """Import an index owner's module by path, once per process."""
    path = path.resolve()
    if path in _MODULES:
        return _MODULES[path]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    sys.path.insert(0, str(path.parent))  # the module's own sibling imports
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(path.parent))
    _MODULES[path] = module
    return module


def _iso(ts: float | None) -> str | None:
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds") if ts else None


def _newest(paths: Iterable[Path]) -> float | None:
    newest = None
    for root in paths:
        files = [root] if root.is_file() else (root.rglob("*") if root.is_dir() else [])
        for f in files:
            if f.suffix in (".md", ".jsonl") and f.is_file():
                m = f.stat().st_mtime
                newest = m if newest is None or m > newest else newest
    return newest


def fuse(lists: dict[str, list[Hit]], limit: int) -> list[Hit]:
    """Reciprocal rank fusion: score(d) = sum over lists of 1 / (RRF_K + rank)."""
    best: dict[str, Hit] = {}
    score: dict[str, float] = {}
    ranks: dict[str, dict[str, int]] = {}
    for name, hits in lists.items():
        for rank, hit in enumerate(hits, 1):
            key = f"{hit.provenance.index}:{hit.id}"
            score[key] = score.get(key, 0.0) + 1.0 / (RRF_K + rank)
            ranks.setdefault(key, {})[name] = rank
            best.setdefault(key, hit)
    order = sorted(score, key=lambda k: (-score[k], min(ranks[k].values()), k))[:limit]
    return [Hit(id=best[k].id, title=best[k].title, kind=best[k].kind, excerpt=best[k].excerpt,
                score=round(score[k], 6), provenance=best[k].provenance, ranks=dict(ranks[k]))
            for k in order]


class VaultReader:
    """The only way an agent should read the Knowledge Factory."""

    def __init__(self, manifest: Manifest | None = None):
        self.manifest = manifest or Manifest.load()
        self.graph: IndexSpec = self.manifest.index("graph")
        self.kb: IndexSpec = self.manifest.index("kb")

    # ---- graph index (Obsidian vault + decision lineage) ---------------------------
    def _graph_module(self) -> ModuleType:
        return load_module(self.graph.module, "_kf_bridge_context_index")

    def _graph_hit(self, row: dict, score: float = 0.0) -> Hit:
        return Hit(id=row["id"], title=row.get("title") or row["id"], kind=row.get("kind") or "note",
                   excerpt=(row.get("excerpt") or "")[:900], score=score,
                   provenance=Provenance(index="graph", source=row.get("source") or "", anchor=None))

    def _graph_keyword(self, con: sqlite3.Connection, text: str, n: int) -> list[Hit]:
        rows = self._graph_module().search(con, text, n)  # no model argument: never touches Ollama
        kinds = {r["id"]: r["kind"] for r in con.execute(
            f"SELECT id,kind FROM nodes WHERE id IN ({','.join('?' * len(rows))})",
            [r["id"] for r in rows])} if rows else {}
        return [self._graph_hit(dict(r) | {"kind": kinds.get(r["id"])}) for r in rows]

    def _graph_vector(self, con: sqlite3.Connection, query: SearchQuery, n: int) -> list[Hit] | None:
        rows = con.execute("""SELECT n.id,n.title,n.kind,n.source,substr(n.body,1,900) AS excerpt,v.value
                              FROM vectors v JOIN nodes n ON n.id=v.node WHERE v.model=?""",
                           (query.vector_model,)).fetchall()
        if not rows:
            return None
        target = query.query_vector
        tnorm = math.sqrt(sum(x * x for x in target))
        scored = []
        for row in rows:
            vec = json.loads(row["value"])
            if len(vec) != len(target):
                raise BridgeError(f"query_vector has {len(target)} dims; index has {len(vec)}")
            norm = math.sqrt(sum(x * x for x in vec)) * tnorm
            cos = sum(a * b for a, b in zip(vec, target)) / norm if norm else 0.0
            scored.append((cos, row))
        scored.sort(key=lambda p: (-p[0], p[1]["id"]))
        return [self._graph_hit(dict(r), round(c, 6)) for c, r in scored[:n]]

    # ---- librarian corpus -----------------------------------------------------------
    def _kb_module(self) -> ModuleType:
        return load_module(self.kb.module, "_kf_bridge_librarian_search")

    def _kb_keyword(self, con: sqlite3.Connection, text: str, n: int) -> tuple[list[Hit], bool]:
        lib = self._kb_module()
        rows, _, coverage = lib.retrieve_scored(con, text, n)
        if coverage is not None and coverage < lib.ABSTAIN_COVERAGE:
            return [], True
        hits = []
        for rowid, source_id, heading, snippet, _ in rows:
            meta = con.execute("""SELECT c.chunk_id, s.title, s.file_path FROM chunks c
                                  JOIN sources s ON s.source_id=c.source_id WHERE c.rowid=?""",
                               (rowid,)).fetchone()
            hits.append(Hit(id=meta["chunk_id"], title=meta["title"], kind="library chunk",
                            excerpt=snippet or "", score=0.0,
                            provenance=Provenance(index="kb", source=source_id, anchor=heading)))
        return hits, False

    # ---- public API -----------------------------------------------------------------
    def search(self, query: SearchQuery) -> SearchResult:
        started = time.perf_counter()
        lists: dict[str, list[Hit]] = {}
        notes: list[str] = []
        abstained: list[str] = []
        mode = SearchMode.KEYWORD
        depth = max(query.limit * 2, 10)
        if "graph" in query.indexes:
            try:
                with closing(connect_ro(self.graph.db)) as con:
                    lists["graph"] = self._graph_keyword(con, query.text, depth)
                    if query.query_vector is not None:
                        vec = self._graph_vector(con, query, depth)
                        if vec is None:
                            notes.append(f"graph has no vectors for {query.vector_model}; keyword only")
                        else:
                            lists["graph-semantic"] = vec
                            mode = SearchMode.HYBRID
            except (FileNotFoundError, sqlite3.Error) as error:
                notes.append(f"graph index unavailable: {error}")
        if "kb" in query.indexes:
            try:
                with closing(connect_ro(self.kb.db)) as con:
                    hits, abstain = self._kb_keyword(con, query.text, depth)
                    lists["kb"] = hits
                    if abstain:
                        abstained.append("kb")
            except (FileNotFoundError, sqlite3.Error) as error:
                notes.append(f"kb index unavailable: {error}")
        return SearchResult(query=query, hits=tuple(fuse(lists, query.limit)), mode=mode,
                            abstained=tuple(abstained), notes=tuple(notes),
                            elapsed_ms=round((time.perf_counter() - started) * 1000, 2))

    def packet(self, node: str, limit: int = 12, hops: int = 2) -> ContextPacket:
        """Bounded neighborhood around a graph node, decision id or unique title."""
        if not 1 <= limit <= 50 or not 1 <= hops <= 3:
            raise BridgeError("limit must be 1..50 and hops 1..3")
        with closing(connect_ro(self.graph.db)) as con:
            try:
                raw = self._graph_module().packet(con, node, limit, hops=hops)
            except ValueError as error:
                raise BridgeError(str(error)) from error
        seed = self._graph_hit(raw["seed"])
        neighbors = tuple(Neighbor(hit=self._graph_hit(r), relation=r.get("relation", ""),
                                   hop=r.get("hop", 1), via=r.get("via", "")) for r in raw["neighbors"])
        return ContextPacket(seed=seed, neighbors=neighbors)

    def status(self) -> tuple[IndexStatus, ...]:
        out = []
        for spec, tables in ((self.graph, ("nodes", "edges", "vectors")),
                             (self.kb, ("sources", "chunks", "claims", "entities", "edges"))):
            exists = spec.db.is_file()
            built = spec.db.stat().st_mtime if exists else None
            newest = _newest(spec.sources)
            counts = {}
            if exists:
                with closing(connect_ro(spec.db)) as con:
                    for table in tables:
                        try:
                            counts[table] = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                        except sqlite3.Error:
                            pass
            # refresh writes generated notes (status page, decision cards) just after the db,
            # so allow a short grace window before calling the index stale
            stale = None if not (built and newest) else newest > built + STALE_GRACE_S
            out.append(IndexStatus(name=spec.name, path=spec.db.relative_to(self.manifest.root).as_posix(),
                                   exists=exists, built_at=_iso(built), newest_source_at=_iso(newest),
                                   stale=stale, counts=counts))
        return tuple(out)

    def node_ids(self) -> set[str]:
        """Graph node ids, used to validate relations in proposals."""
        with closing(connect_ro(self.graph.db)) as con:
            return {r[0] for r in con.execute("SELECT id FROM nodes")}
