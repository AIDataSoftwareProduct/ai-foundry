#!/usr/bin/env python3
"""Rebuild a local librarian SQLite database from local markdown sources.

This script is intentionally generic. The repo ships the code and schema; your
actual source documents and generated database should live in a local ignored
directory such as data/.

Expected local data layout:

    data/
      normalized/*.md
      claims.md
      entities.md
      edges.md

The generated database is disposable. Delete it and rerun this script whenever
the local markdown sources change.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = REPO_ROOT / "data"
DEFAULT_SCHEMA = REPO_ROOT / "schemas" / "knowledge.sql"
ENTITY_COLUMNS = {"entity_id", "name", "kind", "one_liner", "canonical_url", "metadata"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Local directory containing normalized sources and markdown tables.",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=DEFAULT_SCHEMA,
        help="SQLite schema file.",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=None,
        help="Output SQLite path. Defaults to <data-dir>/knowledge.db.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=REPO_ROOT,
        help="Base path used to resolve relative file_path metadata.",
    )
    return parser.parse_args(argv)


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Return (frontmatter_dict, body) for simple YAML-style frontmatter."""
    if not text.startswith("---"):
        return {}, text

    end = text.find("\n---", 3)
    if end == -1:
        return {}, text

    header = text[3:end].strip()
    body = text[end + 4 :].lstrip("\n")
    frontmatter: dict[str, Any] = {}
    current_key: str | None = None

    for line in header.splitlines():
        if not line.strip():
            continue
        if line.startswith("  -") and current_key:
            frontmatter.setdefault(current_key, [])
            if isinstance(frontmatter[current_key], list):
                frontmatter[current_key].append(line.lstrip(" -").strip().strip('"'))
            continue
        if ":" not in line:
            continue

        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        current_key = key

        if value == "":
            frontmatter[key] = []
        elif value.startswith("[") and value.endswith("]"):
            frontmatter[key] = [
                item.strip().strip('"')
                for item in value[1:-1].split(",")
                if item.strip()
            ]
        else:
            frontmatter[key] = value.strip('"')

    return frontmatter, body


def normalize_for_hash(text: str) -> str:
    """Hash normalized content to catch cross-format duplicates."""
    normalized = re.sub(r"[#*_`>\[\]()-]+", " ", text)
    normalized = re.sub(r"\s+", " ", normalized)
    return hashlib.sha256(normalized.lower().strip().encode()).hexdigest()


def md5_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.md5()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def chunk_body(body: str) -> list[tuple[int, str | None, str]]:
    """Split a markdown document by H2 headings."""
    parts = re.split(r"(?m)^##\s+(.+)$", body)
    chunks: list[tuple[int, str | None, str]] = []

    if parts[0].strip():
        chunks.append((0, None, parts[0].strip()))

    for index in range(1, len(parts), 2):
        heading = parts[index].strip()
        content = parts[index + 1].strip() if index + 1 < len(parts) else ""
        if content:
            chunks.append((len(chunks), heading, content))

    return chunks


def parse_md_table(path: Path) -> list[dict[str, str]]:
    """Parse a markdown table into row dictionaries."""
    text = path.read_text(encoding="utf-8")
    lines = [line.strip() for line in text.splitlines() if line.strip().startswith("|")]
    if not lines:
        return []

    header = None
    rows_start = None
    for index in range(len(lines) - 1):
        separator = lines[index + 1]
        if re.match(r"^\|[\s\-:|]+\|$", separator):
            header = [
                cell.strip().lstrip("\ufeff")
                for cell in lines[index].strip("|").split("|")
            ]
            rows_start = index + 2
            break

    if header is None or rows_start is None:
        return []

    rows: list[dict[str, str]] = []
    for line in lines[rows_start:]:
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != len(header):
            continue
        row = dict(zip(header, cells))
        if all(not value or value.startswith("---") for value in row.values()):
            continue
        rows.append(row)

    return rows


def metadata_key(column_name: str) -> str:
    """Normalize unknown markdown-table columns into JSON metadata keys."""
    key = column_name.strip().lower()
    key = re.sub(r"[^a-z0-9]+", "_", key).strip("_")
    return key


def metadata_json(row: dict[str, str], table_path: Path) -> str | None:
    """Return normalized metadata JSON for an entity row.

    Known entity columns map to relational columns. Any extra non-empty columns
    in entities.md are preserved as metadata JSON keys. If the row also has an
    explicit metadata JSON object, that object wins on key collisions.
    """
    inferred: dict[str, str] = {}
    for column, value in row.items():
        if column in ENTITY_COLUMNS:
            continue
        value = (value or "").replace("&#124;", "|").strip()
        if not value:
            continue
        key = metadata_key(column)
        if key:
            inferred[key] = value

    metadata = row.get("metadata")
    parsed: dict[str, object] = {}
    if metadata is not None and metadata != "":
        metadata = metadata.replace("&#124;", "|").strip()
        try:
            loaded = json.loads(metadata)
        except json.JSONDecodeError as exc:
            entity_id = row.get("entity_id", "<unknown>")
            raise ValueError(
                f"Invalid metadata JSON for entity {entity_id} in {table_path}: {exc}"
            ) from exc
        if not isinstance(loaded, dict):
            entity_id = row.get("entity_id", "<unknown>")
            raise ValueError(
                f"metadata for entity {entity_id} in {table_path} must be a JSON object"
            )
        parsed = loaded

    merged = {**inferred, **parsed}
    if not merged:
        return None

    return json.dumps(merged, ensure_ascii=False, sort_keys=True)


def resolve_original_path(repo_root: Path, file_path: str) -> Path:
    path = Path(file_path)
    return path if path.is_absolute() else repo_root / path


def require_data_files(data_dir: Path, schema_path: Path) -> None:
    required = [
        data_dir / "normalized",
        data_dir / "claims.md",
        data_dir / "entities.md",
        data_dir / "edges.md",
        schema_path,
    ]
    missing = [path for path in required if not path.exists()]
    if missing:
        formatted = "\n".join(f"  - {path}" for path in missing)
        raise FileNotFoundError(
            "Missing local librarian input files. Create them locally or pass "
            f"--data-dir/--schema.\n{formatted}"
        )


def rebuild_database(data_dir: Path, schema_path: Path, db_path: Path, repo_root: Path) -> None:
    require_data_files(data_dir, schema_path)

    if db_path.exists():
        db_path.unlink()

    db = sqlite3.connect(db_path)
    try:
        db.executescript(schema_path.read_text(encoding="utf-8"))

        sources_by_content_hash: dict[str, str] = {}
        chunks_by_source: dict[str, list[tuple[int, str | None, str]]] = {}

        for path in sorted((data_dir / "normalized").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            frontmatter, body = parse_frontmatter(text)
            source_id = frontmatter.get("source_id") or path.stem
            title = frontmatter.get("title", source_id)
            file_path = frontmatter.get("file_path", str(path))
            file_type = frontmatter.get("file_type", "markdown")
            parsing_status = frontmatter.get("parsing_status", "ok")
            parsing_notes = frontmatter.get("parsing_notes", "")

            original_path = resolve_original_path(repo_root, file_path)
            md5 = md5_file(original_path)
            byte_count = original_path.stat().st_size if original_path.exists() else None
            content_hash = normalize_for_hash(body)

            duplicate_of = sources_by_content_hash.get(content_hash)
            if duplicate_of is None:
                sources_by_content_hash[content_hash] = source_id

            db.execute(
                "INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (
                    source_id,
                    title,
                    file_path,
                    file_type,
                    byte_count,
                    md5,
                    content_hash,
                    datetime.now().isoformat(timespec="seconds"),
                    parsing_status,
                    parsing_notes,
                    duplicate_of,
                ),
            )

            for alias_path in frontmatter.get("duplicate_aliases", []) or []:
                alias_full = resolve_original_path(repo_root, alias_path)
                alias_id = Path(alias_path).stem.lower().replace(" ", "-")[:60]
                alias_md5 = md5_file(alias_full)
                alias_bytes = alias_full.stat().st_size if alias_full.exists() else None
                alias_type = alias_full.suffix.lstrip(".") if alias_full.exists() else "unknown"

                db.execute(
                    "INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        alias_id,
                        f"{title} ({alias_type})",
                        alias_path,
                        alias_type,
                        alias_bytes,
                        alias_md5,
                        content_hash,
                        datetime.now().isoformat(timespec="seconds"),
                        "ok",
                        f"Duplicate of {source_id}; same content, different file format.",
                        source_id,
                    ),
                )

            chunks_by_source[source_id] = chunk_body(body)

        for source_id, chunks in chunks_by_source.items():
            offset = 0
            for ordinal, heading, text in chunks:
                chunk_id = f"{source_id}#{ordinal}"
                db.execute(
                    "INSERT INTO chunks (chunk_id, source_id, ordinal, heading, text, char_start, char_end) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (chunk_id, source_id, ordinal, heading, text, offset, offset + len(text)),
                )
                offset += len(text)

        entities_path = data_dir / "entities.md"
        for row in parse_md_table(entities_path):
            db.execute(
                "INSERT INTO entities VALUES (?,?,?,?,?,?)",
                (
                    row.get("entity_id"),
                    row.get("name"),
                    row.get("kind"),
                    row.get("one_liner") or "",
                    row.get("canonical_url") or None,
                    metadata_json(row, entities_path),
                ),
            )

        entities = db.execute("SELECT entity_id, name FROM entities").fetchall()
        chunks = db.execute("SELECT chunk_id, text FROM chunks").fetchall()
        for entity_id, name in entities:
            pattern = re.compile(r"\b" + re.escape(name) + r"\b", re.IGNORECASE)
            for chunk_id, text in chunks:
                if pattern.search(text):
                    db.execute(
                        "INSERT OR IGNORE INTO chunk_entity (chunk_id, entity_id) VALUES (?, ?)",
                        (chunk_id, entity_id),
                    )

        for row in parse_md_table(data_dir / "claims.md"):
            claim_id = row.get("claim_id", "")
            if not claim_id.startswith("c-"):
                continue
            try:
                confidence = float(row.get("confidence", "0") or 0)
            except ValueError:
                confidence = 0.0

            db.execute(
                "INSERT INTO claims VALUES (?,?,?,?,?,?,?,?,?)",
                (
                    claim_id,
                    row.get("text"),
                    row.get("kind"),
                    row.get("source_id"),
                    row.get("chunk_id") or None,
                    row.get("evidence_span"),
                    confidence,
                    row.get("extractor") or "manual extraction",
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )

        for row in parse_md_table(data_dir / "edges.md"):
            try:
                confidence = float(row.get("confidence", "1") or 1)
            except ValueError:
                confidence = 1.0

            db.execute(
                "INSERT INTO edges (subject_kind, subject_id, predicate, object_kind, object_id, confidence, notes) "
                "VALUES (?,?,?,?,?,?,?)",
                (
                    row.get("subject_kind"),
                    row.get("subject_id"),
                    row.get("predicate"),
                    row.get("object_kind"),
                    row.get("object_id"),
                    confidence,
                    row.get("notes") or "",
                ),
            )

        for chunk_id, entity_id in db.execute(
            "SELECT chunk_id, entity_id FROM chunk_entity"
        ).fetchall():
            source_id = db.execute(
                "SELECT source_id FROM chunks WHERE chunk_id = ?",
                (chunk_id,),
            ).fetchone()[0]
            db.execute(
                "INSERT INTO edges (subject_kind, subject_id, predicate, object_kind, object_id, confidence, source_id, notes) "
                "VALUES ('source', ?, 'MENTIONS', 'entity', ?, 1.0, ?, ?)",
                (source_id, entity_id, source_id, f"auto-derived from chunk {chunk_id}"),
            )

        db.commit()
    finally:
        db.close()


def print_report(db_path: Path) -> None:
    db = sqlite3.connect(db_path)
    try:
        print("=" * 60)
        print("REBUILD COMPLETE")
        print("=" * 60)
        print(f"  DB: {db_path}")

        for row in db.execute("SELECT * FROM v_source_summary"):
            print(
                f"  source: {row[0]:50s}  chunks={row[4]}  "
                f"claims={row[5]}  dup_of={row[6]}"
            )

        n_entities = db.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        n_edges = db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        n_mentions = db.execute(
            "SELECT COUNT(*) FROM edges WHERE predicate='MENTIONS'"
        ).fetchone()[0]
        n_supports = db.execute(
            "SELECT COUNT(*) FROM edges WHERE predicate='SUPPORTS'"
        ).fetchone()[0]
        n_contradicts = db.execute(
            "SELECT COUNT(*) FROM edges WHERE predicate='CONTRADICTS'"
        ).fetchone()[0]

        print(f"  entities: {n_entities}")
        print(
            f"  edges:    {n_edges}  "
            f"(mentions={n_mentions}  supports={n_supports}  contradicts={n_contradicts})"
        )
    finally:
        db.close()


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    data_dir = args.data_dir.resolve()
    schema_path = args.schema.resolve()
    db_path = (args.db_path or data_dir / "knowledge.db").resolve()
    repo_root = args.repo_root.resolve()

    rebuild_database(data_dir, schema_path, db_path, repo_root)
    print_report(db_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
