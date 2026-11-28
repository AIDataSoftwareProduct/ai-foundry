#!/usr/bin/env python3
"""Local Dex inspection helper.

This is not the user interface. The user interface is the Codex chat trigger:
"use the librarian agent". This script is a deterministic helper the agent can call.
"""

from __future__ import annotations

import argparse
import math
import re
import sqlite3
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1]
DEFAULT_DB = WORKSPACE / "data" / "knowledge.db"


def connect(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(f"librarian knowledge database not found: {db_path}")
    return sqlite3.connect(db_path)


def md(value: object) -> str:
    if value is None:
        return ""
    return str(value).replace("\r\n", " ").replace("\n", " ").replace("|", "\\|")


def print_table(headers: list[str], rows: list[tuple[object, ...]]) -> None:
    print("| " + " | ".join(headers) + " |")
    print("|" + "|".join("---" for _ in headers) + "|")
    for row in rows:
        print("| " + " | ".join(md(value) for value in row) + " |")


def cmd_summary(con: sqlite3.Connection, _args: argparse.Namespace) -> None:
    tables = [
        row[0]
        for row in con.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        )
    ]
    rows = []
    for table in tables:
        count = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
        rows.append((table, count))
    print_table(["table", "rows"], rows)

    print()
    source_rows = con.execute(
        "SELECT source_id, chunks, claims, duplicate_of "
        "FROM v_source_summary ORDER BY source_id"
    ).fetchall()
    print_table(["source_id", "chunks", "claims", "duplicate_of"], source_rows)


def cmd_schema(con: sqlite3.Connection, _args: argparse.Namespace) -> None:
    tables = [
        row[0]
        for row in con.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        )
        if not row[0].startswith("chunks_fts")
    ]
    rows = []
    for table in tables:
        for _cid, column, typ, notnull, _default, pk in con.execute(
            f'PRAGMA table_info("{table}")'
        ):
            rows.append((table, column, typ, notnull, pk))
    print_table(["table", "column", "type", "not_null", "primary_key"], rows)


def cmd_entities(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    sql = "SELECT entity_id, name, kind, one_liner FROM entities"
    params: list[object] = []
    where = []
    if args.kind:
        where.append("kind = ?")
        params.append(args.kind)
    if args.filter:
        where.append("(entity_id LIKE ? OR name LIKE ? OR one_liner LIKE ?)")
        needle = f"%{args.filter}%"
        params.extend([needle, needle, needle])
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY kind, name"
    if args.limit:
        sql += " LIMIT ?"
        params.append(args.limit)
    rows = con.execute(sql, params).fetchall()
    print_table(["entity_id", "name", "kind", "one_liner"], rows)


def cmd_models(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    sql = (
        "SELECT entity_id, name, year, parameters, model_type_objective, training_corpora, paper_url "
        "FROM v_model_entities"
    )
    params: list[object] = []
    where = []
    if args.filter:
        where.append(
            "(entity_id LIKE ? OR name LIKE ? OR model_type_objective LIKE ? OR training_corpora LIKE ?)"
        )
        needle = f"%{args.filter}%"
        params.extend([needle, needle, needle, needle])
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY year, name"
    if args.limit:
        sql += " LIMIT ?"
        params.append(args.limit)
    rows = con.execute(sql, params).fetchall()
    print_table(
        [
            "entity_id",
            "name",
            "year",
            "parameters",
            "model_type_objective",
            "training_corpora",
            "paper_url",
        ],
        rows,
    )


def cmd_claims(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    sql = "SELECT claim_id, kind, source_id, confidence, text FROM claims"
    params: list[object] = []
    where = []
    if args.source:
        where.append("source_id = ?")
        params.append(args.source)
    if args.kind:
        where.append("kind = ?")
        params.append(args.kind)
    if args.filter:
        where.append("(text LIKE ? OR evidence_span LIKE ?)")
        needle = f"%{args.filter}%"
        params.extend([needle, needle])
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY claim_id"
    if args.limit:
        sql += " LIMIT ?"
        params.append(args.limit)
    rows = con.execute(sql, params).fetchall()
    print_table(["claim_id", "kind", "source_id", "confidence", "text"], rows)


STOPWORDS = set(
    "a an and are as at be but by can do does for from how i if in into is it its me my of on or should "
    "so than that the their them then there these they this to was what when where which who why will "
    "with you your we our use using about before after much many more most compared find".split()
)
FTS_OPERATOR = re.compile(r'"|\b(AND|OR|NOT|NEAR)\b')


def fts_query(query: str) -> str:
    """Turn a user question into a safe FTS5 query.

    Queries that already use FTS syntax (quotes, AND/OR/NOT/NEAR) pass through.
    Otherwise: split into words, drop stopwords, quote each term (so hyphens and
    punctuation can't break FTS5), and OR-join so any matching term counts;
    bm25 ranking puts chunks matching more terms first.
    """
    if FTS_OPERATOR.search(query):
        return query
    terms = [t for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9_.+-]*", query) if t.lower() not in STOPWORDS]
    if not terms:
        terms = re.findall(r"[A-Za-z0-9]+", query) or [query]
    return " OR ".join('"' + t.replace('"', '""') + '"' for t in terms)


# LIB-007: FTS5's bm25 floors negative IDF to ~0, so in a small corpus any query
# term found in more than half the chunks ('open', 'LLM', 'code' at N=23) scores
# nothing. retrieve() keeps FTS5 for matching, then re-scores the candidates with
# BM25 using the non-negative (Lucene) IDF log(1 + (N - df + .5) / (df + .5)).
# Term stats come from fts5vocab, so query terms are stemmed exactly like the
# index. Doc length is approximated by characters. Explicit FTS syntax keeps the
# plain bm25 order.
CANDIDATE_SQL = """
    SELECT f.rowid,
           c.source_id,
           c.heading,
           snippet(chunks_fts, 2, '[', ']', '...', 18) AS snippet,
           length(coalesce(c.heading, '')) + length(c.text) AS dl
    FROM chunks_fts f
    JOIN chunks c ON c.rowid = f.rowid
    WHERE chunks_fts MATCH ?
    ORDER BY rank
    LIMIT ?
"""
MAX_CANDIDATES = 200
BM25_K1, BM25_B = 1.2, 0.75


def _query_stems(con: sqlite3.Connection, query: str) -> list[str]:
    """Stem the query with the index's own tokenizer (porter unicode61)."""
    con.execute("CREATE VIRTUAL TABLE IF NOT EXISTS temp.lib_tok USING fts5(x, tokenize='porter unicode61')")
    con.execute("CREATE VIRTUAL TABLE IF NOT EXISTS temp.lib_tokv USING fts5vocab(temp, lib_tok, instance)")
    con.execute("DELETE FROM temp.lib_tok")
    con.execute("INSERT INTO temp.lib_tok(x) VALUES (?)", (query,))
    stems = [r[0] for r in con.execute("SELECT term FROM temp.lib_tokv ORDER BY offset")]
    con.execute("DELETE FROM temp.lib_tok")
    return list(dict.fromkeys(stems))


# LIB-003: abstain instead of answering from one common word. idf_coverage is the
# share of the query's IDF weight (unindexed terms get the maximum IDF) found in
# the top chunk. Step 1 measured negatives <= 0.39 and positives >= 0.46
# (runs/2026-11-26-LIB-003-step1.md); 0.42 sits in the middle of that gap.
ABSTAIN_COVERAGE = 0.42


def retrieve_scored(con: sqlite3.Connection, query: str, k: int):
    """Rank candidates. Returns (rows, scores, idf_coverage of the top row); rows are
    (rowid, source_id, heading, snippet, dl). Coverage is None for explicit FTS syntax."""
    match = fts_query(query)
    rows = con.execute(CANDIDATE_SQL, (match, MAX_CANDIDATES)).fetchall()
    if FTS_OPERATOR.search(query) or not rows:
        return rows[:k], {}, None if rows else 0.0
    words = " ".join(t.replace('""', '"') for t in re.findall(r'"((?:[^"]|"")*)"', match))
    stems = _query_stems(con, words)
    con.execute("CREATE VIRTUAL TABLE IF NOT EXISTS temp.lib_vrow USING fts5vocab(main, chunks_fts, row)")
    con.execute("CREATE VIRTUAL TABLE IF NOT EXISTS temp.lib_vins USING fts5vocab(main, chunks_fts, instance)")
    n, avgdl = con.execute(
        "SELECT count(*), avg(length(coalesce(heading, '')) + length(text)) FROM chunks").fetchone()
    cand = {r[0] for r in rows}
    score = dict.fromkeys(cand, 0.0)
    dl = {r[0]: r[4] for r in rows}
    term_idf: dict[str, float] = {}
    term_docs: dict[str, set[int]] = {}
    for t in stems:
        df_row = con.execute("SELECT doc FROM temp.lib_vrow WHERE term = ?", (t,)).fetchone()
        df = df_row[0] if df_row else 0
        idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
        term_idf[t] = idf
        if not df:
            term_docs[t] = set()
            continue
        tf: dict[int, int] = {}
        for (doc,) in con.execute("SELECT doc FROM temp.lib_vins WHERE term = ?", (t,)):
            if doc in cand:
                tf[doc] = tf.get(doc, 0) + 1
        term_docs[t] = set(tf)
        for doc, f in tf.items():
            norm = BM25_K1 * (1 - BM25_B + BM25_B * dl[doc] / avgdl)
            score[doc] += idf * f * (BM25_K1 + 1) / (f + norm)
    order = {r[0]: i for i, r in enumerate(rows)}  # ties keep FTS5 bm25 order
    rows.sort(key=lambda r: (-score[r[0]], order[r[0]]))
    top = rows[0][0]
    total = sum(term_idf.values())
    coverage = sum(w for t, w in term_idf.items() if top in term_docs[t]) / total if total else 0.0
    return rows[:k], score, coverage


def retrieve(con: sqlite3.Connection, query: str, k: int) -> list[tuple[str, str | None, str]]:
    """Shared search path for the CLI and the eval runner. Returns (source_id, heading, snippet),
    or [] when the top hit covers too little of the question (LIB-003)."""
    rows, _, coverage = retrieve_scored(con, query, k)
    if coverage is not None and coverage < ABSTAIN_COVERAGE:
        return []
    return [(r[1], r[2], r[3]) for r in rows]


def cmd_search(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    rows, _, coverage = retrieve_scored(con, args.query, args.limit)
    if coverage is not None and coverage < ABSTAIN_COVERAGE:
        print(f"Not in the index: the best match covers {coverage:.2f} of the question "
              f"(threshold {ABSTAIN_COVERAGE}).")
        return
    print_table(["source_id", "heading", "snippet"], [(r[1], r[2], r[3]) for r in rows])


def cmd_entity(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    entity = con.execute(
        "SELECT entity_id, name, kind, one_liner, canonical_url, metadata "
        "FROM entities WHERE entity_id = ? OR lower(name) = lower(?)",
        (args.entity, args.entity),
    ).fetchone()
    if entity is None:
        print(f"No entity found for: {args.entity}", file=sys.stderr)
        raise SystemExit(1)

    print_table(
        ["entity_id", "name", "kind", "one_liner", "canonical_url", "metadata"],
        [entity],
    )
    entity_id = entity[0]

    print()
    edge_rows = con.execute(
        """
        SELECT subject_kind, subject_id, predicate, object_kind, object_id, confidence, notes
        FROM edges
        WHERE (subject_kind = 'entity' AND subject_id = ?)
           OR (object_kind = 'entity' AND object_id = ?)
        ORDER BY predicate, confidence DESC
        LIMIT ?
        """,
        (entity_id, entity_id, args.limit),
    ).fetchall()
    print_table(
        ["subject_kind", "subject_id", "predicate", "object_kind", "object_id", "confidence", "notes"],
        edge_rows,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("summary", help="Show table counts and source summary.")
    p.set_defaults(func=cmd_summary)

    p = sub.add_parser("schema", help="Show DB schema.")
    p.set_defaults(func=cmd_schema)

    p = sub.add_parser("entities", help="Show entities.")
    p.add_argument("--kind")
    p.add_argument("--filter")
    p.add_argument("--limit", type=int)
    p.set_defaults(func=cmd_entities)

    p = sub.add_parser("models", help="Show model entities with JSON metadata fields.")
    p.add_argument("--filter")
    p.add_argument("--limit", type=int)
    p.set_defaults(func=cmd_models)

    p = sub.add_parser("claims", help="Show claims.")
    p.add_argument("--kind")
    p.add_argument("--source")
    p.add_argument("--filter")
    p.add_argument("--limit", type=int, default=25)
    p.set_defaults(func=cmd_claims)

    p = sub.add_parser("search", help="Full-text search chunks.")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("entity", help="Show one entity and related edges.")
    p.add_argument("entity")
    p.add_argument("--limit", type=int, default=25)
    p.set_defaults(func=cmd_entity)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    with connect(args.db.resolve()) as con:
        args.func(con, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
