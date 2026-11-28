"""Tests for vault_bridge. Stdlib unittest; no network, no model, no third-party packages.

    python -m unittest discover -s tests -v                 # hermetic fixture tests
    KF_ROOT=C:/Users/Asus/Factory python -m unittest discover -s tests -v   # + live read-only checks
"""

from __future__ import annotations

import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import textwrap
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from vault_bridge import (BridgeError, ClaimDraft, DecisionProposal, Envelope, Manifest,  # noqa: E402
                          NoteProposal, Outbox, Relation, RunRecord, SearchMode, SearchQuery, SourceRef,
                          VaultReader, apply_pending, envelope_from_dict, to_dict)
from vault_bridge.reader import connect_ro, fuse  # noqa: E402
from vault_bridge.types import Hit, Provenance  # noqa: E402

GRAPH_STUB = '''
def search(db, query, limit, model=None):
    assert model is None
    words = " OR ".join('"' + w + '"' for w in query.split())
    return [dict(r) for r in db.execute(
        "SELECT n.id,n.title,n.source,snippet(terms,2,'[',']','…',10) AS excerpt FROM terms "
        "JOIN nodes n ON n.id=terms.id WHERE terms MATCH ? ORDER BY bm25(terms) LIMIT ?", (words, limit))]

def packet(db, key, limit, hops=1):
    seed = db.execute("SELECT * FROM nodes WHERE id=?", (key,)).fetchone()
    if seed is None:
        raise ValueError("Use a unique title or node ID found by search.")
    rows = db.execute("SELECT n.*,e.relation FROM edges e JOIN nodes n ON n.id=e.dst WHERE e.src=?", (key,))
    s = dict(seed); s["excerpt"] = s.pop("body")
    out = []
    for r in rows:
        d = dict(r); d["excerpt"] = d.pop("body"); d.update(hop=1, via=key); out.append(d)
    return {"seed": s, "neighbors": out[:limit]}
'''

KB_STUB = '''
ABSTAIN_COVERAGE = 0.42
def retrieve_scored(con, query, k):
    words = [w for w in query.lower().split() if len(w) > 2]
    rows = con.execute("SELECT c.rowid,c.source_id,c.heading,c.text,length(c.text) FROM chunks c").fetchall()
    hits = [r for r in rows if any(w in r[3].lower() for w in words)]
    if not hits:
        return [], {}, 0.0
    return [(r[0], r[1], r[2], r[3][:40], r[4]) for r in hits[:k]], {}, 1.0
'''


def build_fixture(root: Path) -> None:
    (root / "AGENTS.md").write_text("fixture", encoding="utf-8")
    vault = root / "Foundry/Command center"
    tools = root / "Software-Factory/vault-tools"
    (tools / ".context").mkdir(parents=True)
    (tools / "context_index.py").write_text(GRAPH_STUB, encoding="utf-8")
    for folder in ("Runs", "Inbox", "Agents"):
        (vault / folder).mkdir(parents=True)
    (vault / "Agents/librarian.md").write_text("# librarian\n", encoding="utf-8")
    with closing(sqlite3.connect(tools / ".context/index.sqlite3")) as db:
        db.executescript("""
            CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT, title TEXT, source TEXT, body TEXT);
            CREATE TABLE edges (src TEXT, dst TEXT, relation TEXT, provenance TEXT);
            CREATE VIRTUAL TABLE terms USING fts5(id UNINDEXED, title, body);
            CREATE TABLE vectors (node TEXT, model TEXT, digest TEXT, value TEXT);
            CREATE TABLE state (key TEXT PRIMARY KEY, value TEXT);
        """)
        nodes = [("Agents/librarian", "agent", "librarian", "Agents/librarian.md", "retrieval agent with citations"),
                 ("LIB-DEC-1", "decision", "Lucene IDF", "repo:context/decisions.jsonl:3", "retrieval ranking decision"),
                 ("Knowledge/Factory architecture", "knowledge", "Factory architecture", "Knowledge/Factory architecture.md",
                  "markdown is authoritative and sqlite is a projection")]
        db.executemany("INSERT INTO nodes VALUES (?,?,?,?,?)", nodes)
        db.executemany("INSERT INTO terms VALUES (?,?,?)", [(n[0], n[2], n[4]) for n in nodes])
        db.execute("INSERT INTO edges VALUES ('LIB-DEC-1','Agents/librarian','concerns_agent','x:1')")
        db.executemany("INSERT INTO vectors VALUES (?,?,?,?)", [
            ("Agents/librarian", "emb@1", "d", json.dumps([1.0, 0.0])),
            ("Knowledge/Factory architecture", "emb@1", "d", json.dumps([0.0, 1.0]))])
        db.commit()
    lib = root / "Agent-Factory/agents/librarian"
    (lib / "scripts").mkdir(parents=True)
    (lib / "data").mkdir(parents=True)
    (lib / "scripts/search.py").write_text(KB_STUB, encoding="utf-8")
    with closing(sqlite3.connect(lib / "data/knowledge.db")) as db:
        db.executescript("""
            CREATE TABLE sources (source_id TEXT PRIMARY KEY, title TEXT, file_path TEXT);
            CREATE TABLE chunks (chunk_id TEXT PRIMARY KEY, source_id TEXT, ordinal INT, heading TEXT, text TEXT);
            CREATE TABLE claims (claim_id TEXT); CREATE TABLE entities (entity_id TEXT); CREATE TABLE edges (edge_id INT);
            INSERT INTO sources VALUES ('kuzu-note','Agentic KOS theory','normalized/x.md');
            INSERT INTO chunks VALUES ('kuzu-note#1','kuzu-note',1,'Storage','Avoid Kuzu for new retrieval projects');
        """)
        db.commit()
    (root / "Agent-Factory/context").mkdir(parents=True)


class FixtureCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        build_fixture(self.root)
        self.manifest = Manifest.load(self.root)
        self.reader = VaultReader(self.manifest)

    def tearDown(self) -> None:
        self.tmp.cleanup()


class ContractTests(unittest.TestCase):
    def test_query_validation(self):
        for bad in (dict(text=" "), dict(text="x", limit=0), dict(text="x", limit=51),
                    dict(text="x", indexes=("web",)), dict(text="x", query_vector=(1.0,))):
            with self.subTest(bad=bad), self.assertRaises(BridgeError):
                SearchQuery(**bad)

    def test_proposals_need_provenance(self):
        with self.assertRaises(BridgeError):
            NoteProposal(title="t", summary="s", body_md="", sources=())
        with self.assertRaises(BridgeError):
            DecisionProposal(decision_id="LIB-DEC-1", title="t", context="c", decision="d", evidence=(SourceRef("x"),))
        with self.assertRaises(BridgeError):
            ClaimDraft(text="c", kind="rumour", source=SourceRef("x"), confidence=0.5)
        with self.assertRaises(BridgeError):
            Relation(relation="Bad Name", target="Agents/librarian")

    def test_envelope_round_trip_and_unknown_fields(self):
        env = Envelope.wrap(RunRecord(run_id="LIB-010-r1", agent="librarian", status="ok", summary="64/64",
                                      metrics={"pass": 64}), from_agent="librarian", run_id="LIB-010-r1")
        data = to_dict(env)
        self.assertEqual(envelope_from_dict(json.loads(json.dumps(data))), env)
        data["payload"]["rogue"] = 1
        with self.assertRaises(BridgeError):
            envelope_from_dict(data)

    def test_fuse_rewards_agreement(self):
        def h(i, idx):
            return Hit(id=i, title=i, kind="k", excerpt="", score=0, provenance=Provenance(idx, i, None))
        fused = fuse({"a": [h("x", "graph"), h("y", "graph")], "b": [h("y", "graph"), h("z", "graph")]}, 3)
        self.assertEqual(fused[0].id, "y")
        self.assertEqual(fused[0].ranks, {"a": 2, "b": 1})


class ReaderTests(FixtureCase):
    def test_search_fuses_both_indexes(self):
        res = self.reader.search(SearchQuery("kuzu retrieval", limit=5))
        self.assertEqual(res.mode, SearchMode.KEYWORD)
        self.assertEqual({h.provenance.index for h in res.hits}, {"graph", "kb"})
        kb = next(h for h in res.hits if h.provenance.index == "kb")
        self.assertEqual((kb.id, kb.provenance.source, kb.provenance.anchor), ("kuzu-note#1", "kuzu-note", "Storage"))

    def test_kb_abstains_explicitly(self):
        res = self.reader.search(SearchQuery("zzqx", indexes=("kb",)))
        self.assertEqual((res.hits, res.abstained), ((), ("kb",)))

    def test_hybrid_uses_caller_vector_only(self):
        res = self.reader.search(SearchQuery("projection", indexes=("graph",), query_vector=(1.0, 0.0), vector_model="emb@1"))
        self.assertEqual(res.mode, SearchMode.HYBRID)
        self.assertTrue(any("graph-semantic" in h.ranks for h in res.hits))
        res = self.reader.search(SearchQuery("projection", indexes=("graph",), query_vector=(1.0, 0.0), vector_model="other@2"))
        self.assertEqual(res.mode, SearchMode.KEYWORD)
        self.assertTrue(any("no vectors" in n for n in res.notes))

    def test_missing_index_degrades_with_note(self):
        os.replace(self.reader.kb.db, self.reader.kb.db.with_suffix(".gone"))
        res = self.reader.search(SearchQuery("retrieval"))
        self.assertTrue(res.hits)
        self.assertTrue(any("kb index unavailable" in n for n in res.notes))

    def test_read_only(self):
        with closing(connect_ro(self.reader.graph.db)) as con, self.assertRaises(sqlite3.OperationalError):
            con.execute("DELETE FROM nodes")

    def test_no_network_on_read_path(self):
        with mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network used")):
            self.reader.search(SearchQuery("retrieval", query_vector=(0.0, 1.0), vector_model="emb@1"))
            self.reader.packet("LIB-DEC-1")
            self.reader.status()

    def test_packet_and_status(self):
        pkt = self.reader.packet("LIB-DEC-1")
        self.assertEqual([(n.relation, n.hit.id) for n in pkt.neighbors], [("concerns_agent", "Agents/librarian")])
        with self.assertRaises(BridgeError):
            self.reader.packet("nope")
        names = {s.name: s for s in self.reader.status()}
        self.assertEqual(names["kb"].counts["chunks"], 1)


class WriteTests(FixtureCase):
    def note(self, **kw):
        base = dict(title="Kuzu is archived", summary="Prefer SQLite for small graphs.",
                    body_md="Body.\n- supports:: [[Agents/librarian]]\n",
                    sources=(SourceRef("normalized/agentic-knowledge-os-theory.md", "Storage"),),
                    claims=(ClaimDraft("Kuzu was archived", "fact", SourceRef("kuzu-note#1"), 0.9),),
                    relations=(Relation("concerns", "Agents/librarian"), Relation("uses", "Nowhere/ghost")))
        base.update(kw)
        return Envelope.wrap(NoteProposal(**base), from_agent="librarian", run_id="LIB-010-r1")

    def test_submit_apply_is_single_writer_and_idempotent(self):
        outbox = Outbox(self.manifest)
        env = self.note()
        outbox.submit(env)
        first = apply_pending(self.manifest)
        self.assertEqual(len(first.applied), 1)
        path = self.root / first.applied[0][1]
        text = path.read_text(encoding="utf-8")
        self.assertTrue(path.is_relative_to(self.manifest.proposals))
        self.assertIn('status: "proposed"', text)
        self.assertIn("- concerns:: [[Agents/librarian]]", text)            # resolvable relation kept
        self.assertNotIn("uses:: [[Nowhere/ghost]]", text)                  # unresolvable one not linked
        self.assertIn("- supports: [[Agents/librarian]]", text)             # body injection defused
        self.assertEqual(outbox.pending(), [])
        # same envelope again: skipped, never duplicated or overwritten
        (outbox.pending_dir / "again.json").write_text(json.dumps(to_dict(env)), encoding="utf-8")
        second = apply_pending(self.manifest)
        self.assertEqual((second.applied, len(second.skipped)), ([], 1))
        self.assertEqual(len(list(self.manifest.proposals.glob("*.md"))), 1)

    def test_bad_envelope_is_rejected_with_reason(self):
        outbox = Outbox(self.manifest)
        outbox.pending_dir.mkdir(parents=True)
        (outbox.pending_dir / "bad.json").write_text('{"kind": "note_proposal", "payload": {}}', encoding="utf-8")
        report = apply_pending(self.manifest)
        self.assertEqual(len(report.rejected), 1)
        self.assertTrue((outbox.rejected_dir / "bad.reason.txt").is_file())

    def test_run_record_and_decision(self):
        outbox = Outbox(self.manifest)
        outbox.submit(Envelope.wrap(RunRecord(run_id="OBS-009", agent="librarian", status="ok", summary="64/64",
                                              metrics={"pass": 64}), from_agent="observability", run_id="OBS-009"))
        outbox.submit(Envelope.wrap(DecisionProposal(decision_id="LIB-DEC-20261127-001", title="Adopt bridge",
                                                     context="c", decision="d", evidence=(SourceRef("x.json"),)),
                                    from_agent="architect", run_id="ARCH-009"))
        report = apply_pending(self.manifest)
        paths = sorted(p for _, p in report.applied)
        self.assertTrue(any(p.startswith("Foundry/Command center/Runs/OBS-009") for p in paths))
        self.assertTrue(any("LIB-DEC-20261127-001" in p and "Inbox/Proposed" in p for p in paths))
        run = (self.root / next(p for p in paths if "Runs" in p)).read_text(encoding="utf-8")
        self.assertIn("- performed_by:: [[Agents/librarian]]", run)


class IsolationTest(unittest.TestCase):
    def test_import_loads_no_model_or_http_client(self):
        code = ("import sys; import vault_bridge; "
                "bad = [m for m in sys.modules if m.split('.')[0] in "
                "('openai','anthropic','google','ollama','langchain','langgraph','httpx','requests','urllib3') "
                "or m in ('urllib.request','http.client','vault_bridge.embedders')]; print(bad)")
        out = subprocess.run([sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.strip(), "[]")


@unittest.skipUnless(os.environ.get("KF_ROOT"), "set KF_ROOT to run live read-only checks")
class LiveVaultTests(unittest.TestCase):
    """Runs against the real Factory, read-only."""

    @classmethod
    def setUpClass(cls):
        cls.manifest = Manifest.load()
        cls.reader = VaultReader(cls.manifest)

    def test_librarian_parity_on_its_own_eval(self):
        lib = self.reader._kb_module()
        tasks = [json.loads(l) for l in (self.manifest.root / "Agent-Factory/agents/librarian/evals/tasks.jsonl")
                 .read_text(encoding="utf-8").splitlines() if l.strip()]
        with closing(connect_ro(self.reader.kb.db)) as con:
            for t in tasks:
                expected = [r[0] for r in lib.retrieve(con, t["question"], 5)]
                got = [h.provenance.source for h in
                       self.reader.search(SearchQuery(t["question"], limit=5, indexes=("kb",))).hits]
                self.assertEqual(got[:len(expected)], expected, t["id"])

    def test_graph_audit_cases_still_rank(self):
        cases = json.loads((self.manifest.index("graph").module.parent / "factory_audit_cases.json").read_text(encoding="utf-8"))
        cases = cases.get("cases", cases) if isinstance(cases, dict) else cases
        mod = self.reader._graph_module()
        with closing(connect_ro(self.reader.graph.db)) as con:
            for case in cases:
                q = case.get("query") or case.get("question")
                if not q:
                    continue
                direct = [r["id"] for r in mod.search(con, q, 6)]
                bridged = [h.id for h in self.reader.search(SearchQuery(q, limit=6, indexes=("graph",))).hits]
                self.assertEqual(bridged, direct, q)

    def test_live_read_path_has_no_network(self):
        with mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network used")):
            res = self.reader.search(SearchQuery("retrieval evaluation decision"))
        self.assertTrue(res.hits)


if __name__ == "__main__":
    unittest.main()
