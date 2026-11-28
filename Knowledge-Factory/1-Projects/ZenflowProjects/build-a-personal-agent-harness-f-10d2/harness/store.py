from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Optional

from .models import Artifact, ArtifactKind, Message, MessageRole, Run, RunStatus, Step, StepKind, ToolCall


SCHEMA = """\
CREATE TABLE IF NOT EXISTS runs (
  id TEXT PRIMARY KEY,
  goal TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  finished_at TEXT,
  brief_path TEXT,
  error TEXT,
  total_input_tokens INTEGER NOT NULL DEFAULT 0,
  total_output_tokens INTEGER NOT NULL DEFAULT 0,
  total_cache_read INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS steps (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  idx INTEGER NOT NULL,
  kind TEXT NOT NULL,
  summary TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_steps_run ON steps(run_id);
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  step_id INTEGER,
  role TEXT NOT NULL,
  content_json TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_messages_run ON messages(run_id);
CREATE TABLE IF NOT EXISTS tool_calls (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  step_id INTEGER,
  tool_name TEXT NOT NULL,
  input_json TEXT NOT NULL,
  output_json TEXT,
  duration_ms INTEGER,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tool_calls_run ON tool_calls(run_id);
CREATE TABLE IF NOT EXISTS artifacts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  path TEXT NOT NULL,
  meta_json TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_artifacts_run ON artifacts(run_id);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse_dt(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    return datetime.fromisoformat(s)


class Store:
    """Thread-safe SQLite store. One connection per Store instance, guarded by a lock."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._lock = threading.RLock()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(SCHEMA)

    @contextmanager
    def _cursor(self) -> Iterator[sqlite3.Cursor]:
        with self._lock:
            cur = self._conn.cursor()
            try:
                yield cur
            finally:
                cur.close()

    # --- runs ---

    def create_run(self, goal: str) -> Run:
        run_id = uuid.uuid4().hex[:12]
        now = _now()
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO runs (id, goal, status, created_at) VALUES (?, ?, ?, ?)",
                (run_id, goal, "queued", now),
            )
        return Run(id=run_id, goal=goal, status="queued", created_at=_parse_dt(now))

    def update_run_status(self, run_id: str, status: RunStatus, error: Optional[str] = None) -> None:
        with self._cursor() as cur:
            if status in ("done", "error"):
                cur.execute(
                    "UPDATE runs SET status=?, error=?, finished_at=? WHERE id=?",
                    (status, error, _now(), run_id),
                )
            else:
                cur.execute("UPDATE runs SET status=?, error=? WHERE id=?", (status, error, run_id))

    def set_brief_path(self, run_id: str, brief_path: str) -> None:
        with self._cursor() as cur:
            cur.execute("UPDATE runs SET brief_path=? WHERE id=?", (brief_path, run_id))

    def add_usage(self, run_id: str, input_tokens: int, output_tokens: int, cache_read: int) -> None:
        with self._cursor() as cur:
            cur.execute(
                """UPDATE runs SET
                       total_input_tokens = total_input_tokens + ?,
                       total_output_tokens = total_output_tokens + ?,
                       total_cache_read   = total_cache_read   + ?
                   WHERE id=?""",
                (input_tokens, output_tokens, cache_read, run_id),
            )

    def get_run(self, run_id: str) -> Optional[Run]:
        with self._cursor() as cur:
            row = cur.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone()
        return _row_to_run(row) if row else None

    def list_runs(self, limit: int = 50) -> list[Run]:
        with self._cursor() as cur:
            rows = cur.execute(
                "SELECT * FROM runs ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [_row_to_run(r) for r in rows]

    # --- steps ---

    def add_step(self, run_id: str, kind: StepKind, summary: Optional[str] = None) -> Step:
        with self._cursor() as cur:
            idx_row = cur.execute(
                "SELECT COALESCE(MAX(idx), -1) + 1 AS next_idx FROM steps WHERE run_id=?",
                (run_id,),
            ).fetchone()
            idx = int(idx_row["next_idx"])
            now = _now()
            cur.execute(
                "INSERT INTO steps (run_id, idx, kind, summary, created_at) VALUES (?,?,?,?,?)",
                (run_id, idx, kind, summary, now),
            )
            step_id = cur.lastrowid
        return Step(id=step_id, run_id=run_id, idx=idx, kind=kind, summary=summary, created_at=_parse_dt(now))

    def update_step_summary(self, step_id: int, summary: str) -> None:
        with self._cursor() as cur:
            cur.execute("UPDATE steps SET summary=? WHERE id=?", (summary, step_id))

    def list_steps(self, run_id: str) -> list[Step]:
        with self._cursor() as cur:
            rows = cur.execute(
                "SELECT * FROM steps WHERE run_id=? ORDER BY idx ASC", (run_id,)
            ).fetchall()
        return [
            Step(
                id=r["id"], run_id=r["run_id"], idx=r["idx"], kind=r["kind"],
                summary=r["summary"], created_at=_parse_dt(r["created_at"]),
            )
            for r in rows
        ]

    # --- messages ---

    def add_message(self, run_id: str, role: MessageRole, content: Any, step_id: Optional[int] = None) -> Message:
        now = _now()
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO messages (run_id, step_id, role, content_json, created_at) VALUES (?,?,?,?,?)",
                (run_id, step_id, role, json.dumps(content), now),
            )
            mid = cur.lastrowid
        return Message(id=mid, run_id=run_id, step_id=step_id, role=role, content=content, created_at=_parse_dt(now))

    def list_messages(self, run_id: str) -> list[Message]:
        with self._cursor() as cur:
            rows = cur.execute(
                "SELECT * FROM messages WHERE run_id=? ORDER BY id ASC", (run_id,)
            ).fetchall()
        return [
            Message(
                id=r["id"], run_id=r["run_id"], step_id=r["step_id"], role=r["role"],
                content=json.loads(r["content_json"]), created_at=_parse_dt(r["created_at"]),
            )
            for r in rows
        ]

    # --- tool calls ---

    def add_tool_call(
        self, run_id: str, tool_name: str, input_data: Any,
        output_data: Any = None, duration_ms: Optional[int] = None,
        step_id: Optional[int] = None,
    ) -> ToolCall:
        now = _now()
        with self._cursor() as cur:
            cur.execute(
                """INSERT INTO tool_calls (run_id, step_id, tool_name, input_json, output_json, duration_ms, created_at)
                   VALUES (?,?,?,?,?,?,?)""",
                (run_id, step_id, tool_name, json.dumps(input_data),
                 json.dumps(output_data) if output_data is not None else None,
                 duration_ms, now),
            )
            tid = cur.lastrowid
        return ToolCall(
            id=tid, run_id=run_id, step_id=step_id, tool_name=tool_name,
            input=input_data, output=output_data, duration_ms=duration_ms,
            created_at=_parse_dt(now),
        )

    def list_tool_calls(self, run_id: str) -> list[ToolCall]:
        with self._cursor() as cur:
            rows = cur.execute(
                "SELECT * FROM tool_calls WHERE run_id=? ORDER BY id ASC", (run_id,)
            ).fetchall()
        return [
            ToolCall(
                id=r["id"], run_id=r["run_id"], step_id=r["step_id"],
                tool_name=r["tool_name"], input=json.loads(r["input_json"]),
                output=json.loads(r["output_json"]) if r["output_json"] else None,
                duration_ms=r["duration_ms"], created_at=_parse_dt(r["created_at"]),
            )
            for r in rows
        ]

    # --- artifacts ---

    def add_artifact(self, run_id: str, kind: ArtifactKind, path: str, meta: Optional[dict] = None) -> Artifact:
        now = _now()
        meta = meta or {}
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO artifacts (run_id, kind, path, meta_json, created_at) VALUES (?,?,?,?,?)",
                (run_id, kind, path, json.dumps(meta), now),
            )
            aid = cur.lastrowid
        return Artifact(id=aid, run_id=run_id, kind=kind, path=path, meta=meta, created_at=_parse_dt(now))

    def list_artifacts(self, run_id: str) -> list[Artifact]:
        with self._cursor() as cur:
            rows = cur.execute(
                "SELECT * FROM artifacts WHERE run_id=? ORDER BY id ASC", (run_id,)
            ).fetchall()
        return [
            Artifact(
                id=r["id"], run_id=r["run_id"], kind=r["kind"], path=r["path"],
                meta=json.loads(r["meta_json"]) if r["meta_json"] else {},
                created_at=_parse_dt(r["created_at"]),
            )
            for r in rows
        ]

    def close(self) -> None:
        with self._lock:
            self._conn.close()


def _row_to_run(row: sqlite3.Row) -> Run:
    return Run(
        id=row["id"],
        goal=row["goal"],
        status=row["status"],
        created_at=_parse_dt(row["created_at"]),
        finished_at=_parse_dt(row["finished_at"]),
        brief_path=row["brief_path"],
        error=row["error"],
        total_input_tokens=row["total_input_tokens"],
        total_output_tokens=row["total_output_tokens"],
        total_cache_read=row["total_cache_read"],
    )
