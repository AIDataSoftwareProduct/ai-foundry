from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any


AGENT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = AGENT_ROOT / "data" / "knowledge.db"
DEFAULT_QUALITY_DIR = AGENT_ROOT / "quality"

REQUIRED_TABLES = {
    "sources",
    "chunks",
    "chunks_fts",
    "claims",
    "entities",
    "chunk_entity",
    "edges",
}

REQUIRED_VIEWS = {
    "v_source_summary",
    "v_orphan_entities",
    "v_contradictions",
    "v_model_entities",
}

KNOWN_ENTITY_KINDS = {
    "company",
    "concept",
    "dataset",
    "framework",
    "model",
    "paper",
    "person",
    "tool",
}

KNOWN_EDGE_KINDS = {"entity", "claim", "source"}
KNOWN_PREDICATES = {
    "ASKS",
    "CONTRADICTS",
    "DERIVED_FROM",
    "MENTIONS",
    "PART_OF",
    "RELATED_TO",
    "SUPPORTS",
    "USED_FOR",
}


class Reporter:
    def __init__(self) -> None:
        self.results: list[dict[str, Any]] = []

    def add(self, severity: str, check: str, message: str, details: Any = None) -> None:
        self.results.append(
            {
                "severity": severity,
                "check": check,
                "message": message,
                "details": details,
            }
        )

    def pass_(self, check: str, message: str, details: Any = None) -> None:
        self.add("pass", check, message, details)

    def warn(self, check: str, message: str, details: Any = None) -> None:
        self.add("warn", check, message, details)

    def fail(self, check: str, message: str, details: Any = None) -> None:
        self.add("fail", check, message, details)

    def counts(self) -> dict[str, int]:
        out = {"pass": 0, "warn": 0, "fail": 0}
        for result in self.results:
            out[result["severity"]] += 1
        return out


def connect(db_path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con


def scalar(con: sqlite3.Connection, sql: str, params: tuple[Any, ...] = ()) -> Any:
    return con.execute(sql, params).fetchone()[0]


def rows(con: sqlite3.Connection, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    return [dict(row) for row in con.execute(sql, params).fetchall()]


def object_exists(con: sqlite3.Connection, name: str, kind: str) -> bool:
    return (
        scalar(
            con,
            "select count(*) from sqlite_master where type = ? and name = ?",
            (kind, name),
        )
        > 0
    )


def endpoint_exists(con: sqlite3.Connection, kind: str, object_id: str) -> bool:
    if kind == "entity":
        return scalar(con, "select count(*) from entities where entity_id = ?", (object_id,)) > 0
    if kind == "claim":
        return scalar(con, "select count(*) from claims where claim_id = ?", (object_id,)) > 0
    if kind == "source":
        return scalar(con, "select count(*) from sources where source_id = ?", (object_id,)) > 0
    return False


def collect_counts(con: sqlite3.Connection) -> dict[str, int]:
    count_names = [
        "sources",
        "chunks",
        "claims",
        "entities",
        "chunk_entity",
        "edges",
    ]
    return {name: int(scalar(con, f"select count(*) from {name}")) for name in count_names}


def run_checks(con: sqlite3.Connection, reporter: Reporter) -> dict[str, Any]:
    for table in sorted(REQUIRED_TABLES):
        if object_exists(con, table, "table"):
            reporter.pass_("schema.table", f"required table exists: {table}")
        else:
            reporter.fail("schema.table", f"missing required table: {table}")

    for view in sorted(REQUIRED_VIEWS):
        if object_exists(con, view, "view"):
            reporter.pass_("schema.view", f"required view exists: {view}")
        else:
            reporter.warn("schema.view", f"missing expected view: {view}")

    fk_errors = rows(con, "pragma foreign_key_check")
    if fk_errors:
        reporter.fail("schema.foreign_keys", "foreign key check failed", fk_errors)
    else:
        reporter.pass_("schema.foreign_keys", "foreign key check passed")

    counts = collect_counts(con)
    reporter.pass_("cdc.counts", "current table counts captured", counts)

    fts_count = int(scalar(con, "select count(*) from chunks_fts"))
    if fts_count == counts["chunks"]:
        reporter.pass_("context.fts", "FTS row count matches chunks", {"chunks": counts["chunks"]})
    else:
        reporter.fail(
            "context.fts",
            "FTS row count does not match chunks",
            {"chunks": counts["chunks"], "chunks_fts": fts_count},
        )

    duplicate_ordinals = rows(
        con,
        """
        select source_id, ordinal, count(*) as n
        from chunks
        group by source_id, ordinal
        having n > 1
        """,
    )
    if duplicate_ordinals:
        reporter.fail("chunks.ordinal", "duplicate chunk ordinals found", duplicate_ordinals)
    else:
        reporter.pass_("chunks.ordinal", "chunk ordinals are unique per source")

    empty_chunks = rows(con, "select chunk_id from chunks where trim(text) = '' limit 20")
    if empty_chunks:
        reporter.fail("chunks.text", "empty chunks found", empty_chunks)
    else:
        reporter.pass_("chunks.text", "all chunks contain text")

    bad_ranges = rows(
        con,
        """
        select chunk_id, char_start, char_end
        from chunks
        where char_start is not null
          and char_end is not null
          and char_start > char_end
        limit 20
        """,
    )
    if bad_ranges:
        reporter.fail("chunks.range", "invalid chunk character ranges found", bad_ranges)
    else:
        reporter.pass_("chunks.range", "chunk character ranges are valid")

    bad_claims = rows(
        con,
        """
        select claim_id, confidence, evidence_span
        from claims
        where confidence < 0
           or confidence > 1
           or trim(evidence_span) = ''
        limit 20
        """,
    )
    if bad_claims:
        reporter.fail("claims.contract", "claims missing evidence or valid confidence", bad_claims)
    else:
        reporter.pass_("claims.contract", "claims preserve evidence and confidence range")

    invalid_metadata = rows(
        con,
        """
        select entity_id, name
        from entities
        where metadata is not null
          and trim(metadata) != ''
          and json_valid(metadata) = 0
        limit 20
        """,
    )
    if invalid_metadata:
        reporter.fail("entities.metadata", "invalid entity metadata JSON found", invalid_metadata)
    else:
        reporter.pass_("entities.metadata", "entity metadata JSON is valid")

    unknown_kinds = rows(
        con,
        f"""
        select kind, count(*) as n
        from entities
        where kind not in ({",".join("?" for _ in KNOWN_ENTITY_KINDS)})
        group by kind
        order by n desc
        """,
        tuple(sorted(KNOWN_ENTITY_KINDS)),
    )
    if unknown_kinds:
        reporter.warn("entities.kind", "unknown entity kinds found", unknown_kinds)
    else:
        reporter.pass_("entities.kind", "entity kinds are in the known local set")

    duplicate_names = rows(
        con,
        """
        select lower(name) as name_key, kind, count(*) as n
        from entities
        group by lower(name), kind
        having n > 1
        order by n desc
        limit 20
        """,
    )
    if duplicate_names:
        reporter.warn("entities.duplicates", "duplicate entity names need alias review", duplicate_names)
    else:
        reporter.pass_("entities.duplicates", "no duplicate entity names by kind")

    orphan_entities = rows(con, "select entity_id, name from v_orphan_entities limit 20")
    orphan_count = int(scalar(con, "select count(*) from v_orphan_entities"))
    if orphan_count:
        reporter.warn(
            "entities.context",
            "entities without chunk mentions found",
            {"count": orphan_count, "examples": orphan_entities},
        )
    else:
        reporter.pass_("entities.context", "all entities are linked to at least one chunk")

    bad_edge_values = rows(
        con,
        f"""
        select edge_id, subject_kind, predicate, object_kind, confidence
        from edges
        where subject_kind not in ({",".join("?" for _ in KNOWN_EDGE_KINDS)})
           or object_kind not in ({",".join("?" for _ in KNOWN_EDGE_KINDS)})
           or predicate not in ({",".join("?" for _ in KNOWN_PREDICATES)})
           or confidence < 0
           or confidence > 1
        limit 50
        """,
        tuple(sorted(KNOWN_EDGE_KINDS))
        + tuple(sorted(KNOWN_EDGE_KINDS))
        + tuple(sorted(KNOWN_PREDICATES)),
    )
    if bad_edge_values:
        reporter.fail("kg.edge_contract", "edges have invalid kind, predicate, or confidence", bad_edge_values)
    else:
        reporter.pass_("kg.edge_contract", "edge kinds, predicates, and confidence values are valid")

    missing_endpoints = []
    for edge in con.execute(
        "select edge_id, subject_kind, subject_id, object_kind, object_id from edges"
    ):
        if not endpoint_exists(con, edge["subject_kind"], edge["subject_id"]):
            missing_endpoints.append(
                {
                    "edge_id": edge["edge_id"],
                    "side": "subject",
                    "kind": edge["subject_kind"],
                    "id": edge["subject_id"],
                }
            )
        if not endpoint_exists(con, edge["object_kind"], edge["object_id"]):
            missing_endpoints.append(
                {
                    "edge_id": edge["edge_id"],
                    "side": "object",
                    "kind": edge["object_kind"],
                    "id": edge["object_id"],
                }
            )
        if len(missing_endpoints) >= 50:
            break
    if missing_endpoints:
        reporter.fail("kg.edge_endpoints", "edges point to missing nodes", missing_endpoints)
    else:
        reporter.pass_("kg.edge_endpoints", "all checked edge endpoints exist")

    unlinked_chunks = int(
        scalar(
            con,
            """
            select count(*)
            from chunks c
            left join chunk_entity ce on ce.chunk_id = c.chunk_id
            where ce.chunk_id is null
            """,
        )
    )
    if unlinked_chunks:
        reporter.warn("context.chunk_entity", "chunks without entity links found", {"count": unlinked_chunks})
    else:
        reporter.pass_("context.chunk_entity", "all chunks have entity links")

    return {"counts": counts}


def diff_latest(quality_dir: Path, current_counts: dict[str, int]) -> dict[str, int] | None:
    latest = quality_dir / "latest_qa.json"
    if not latest.exists():
        return None
    previous = json.loads(latest.read_text(encoding="utf-8"))
    previous_counts = previous.get("counts", {})
    return {
        key: int(current_counts.get(key, 0)) - int(previous_counts.get(key, 0))
        for key in sorted(set(previous_counts) | set(current_counts))
    }


def write_snapshot(quality_dir: Path, payload: dict[str, Any]) -> None:
    quality_dir.mkdir(parents=True, exist_ok=True)
    timestamp = payload["generated_at"].replace(":", "").replace("-", "").replace("T", "-")
    snapshot = quality_dir / f"qa-{timestamp}.json"
    latest = quality_dir / "latest_qa.json"
    text = json.dumps(payload, indent=2, sort_keys=True)
    snapshot.write_text(text + "\n", encoding="utf-8")
    latest.write_text(text + "\n", encoding="utf-8")


def print_markdown(payload: dict[str, Any]) -> None:
    counts = payload["summary"]
    print("| severity | count |")
    print("|---|---:|")
    for key in ("fail", "warn", "pass"):
        print(f"| {key} | {counts[key]} |")

    print()
    print("| check | severity | message |")
    print("|---|---|---|")
    for result in payload["results"]:
        message = str(result["message"]).replace("|", ";")
        print(f"| {result['check']} | {result['severity']} | {message} |")

    if payload.get("cdc_delta") is not None:
        print()
        print("| table | delta since latest snapshot |")
        print("|---|---:|")
        for key, value in payload["cdc_delta"].items():
            print(f"| {key} | {value} |")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local librarian QA checks.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--quality-dir", type=Path, default=DEFAULT_QUALITY_DIR)
    parser.add_argument("--write-snapshot", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.db.exists():
        raise SystemExit(f"DB does not exist: {args.db}")

    reporter = Reporter()
    with connect(args.db) as con:
        run_state = run_checks(con, reporter)

    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "db": str(args.db),
        "summary": reporter.counts(),
        "counts": run_state["counts"],
        "cdc_delta": diff_latest(args.quality_dir, run_state["counts"]),
        "results": reporter.results,
    }

    if args.write_snapshot:
        write_snapshot(args.quality_dir, payload)

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print_markdown(payload)

    return 1 if payload["summary"]["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
