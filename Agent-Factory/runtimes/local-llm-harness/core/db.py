"""EDGE context DB — SQLite is the source of truth.

Every run, every LLM call, every artifact is logged here. The DB is what
makes a weak-model pipeline inspectable, replayable, and auditable.
Pure stdlib. No dependencies.
"""
import sqlite3
import json
import hashlib
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "edge.sqlite"

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
  run_id        TEXT PRIMARY KEY,
  pipeline      TEXT NOT NULL,
  goal          TEXT NOT NULL,
  started_at    TEXT NOT NULL,
  completed_at  TEXT,
  status        TEXT,
  artifact_path TEXT
);
CREATE TABLE IF NOT EXISTS calls (
  call_id       TEXT PRIMARY KEY,
  run_id        TEXT NOT NULL,
  step          INTEGER NOT NULL,
  agent         TEXT NOT NULL,
  model_id      TEXT NOT NULL,
  reasoning     TEXT,
  fmt           TEXT,
  input         TEXT NOT NULL,
  output        TEXT NOT NULL,
  latency_ms    INTEGER,
  status        TEXT,
  sample_idx    INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS artifacts (
  artifact_id  TEXT PRIMARY KEY,
  run_id       TEXT NOT NULL,
  path         TEXT NOT NULL,
  content_hash TEXT NOT NULL,
  committed_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS failures (
  failure_id  TEXT PRIMARY KEY,
  call_id     TEXT,
  pattern     TEXT NOT NULL,
  description TEXT,
  mitigation  TEXT,
  logged_at   TEXT NOT NULL
);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(failures)")}
    if "run_id" not in cols:  # OBS-002 migration: link failures to runs (idempotent)
        conn.execute("ALTER TABLE failures ADD COLUMN run_id TEXT")
        conn.commit()
    return conn


# Terminal run statuses (OBS-002). 'running' must never be left behind.
OK, FAILED, ERROR, INTERRUPTED, ABANDONED = "ok", "failed", "error", "interrupted", "abandoned"
# Failure patterns: keep this vocabulary small so the learn loop can count them.
EXEC_ERROR, MAX_ATTEMPTS, MAX_STEPS, PARSE_ERROR = "exec_error", "max_attempts", "max_steps", "parse_error"


def log_failure(conn, run_id, pattern: str, description: str = "", call_id=None) -> str:
    failure_id = new_id("fail")
    conn.execute(
        "INSERT INTO failures(failure_id,call_id,pattern,description,logged_at,run_id) VALUES (?,?,?,?,?,?)",
        (failure_id, call_id, pattern, description[:1000], now(), run_id),
    )
    conn.commit()
    return failure_id


class _Run:
    def __init__(self, run_id):
        self.id, self.status, self.artifact_path = run_id, OK, None


@contextmanager
def run(conn, pipeline: str, goal: str):
    """Wrap a run so it always ends in a terminal status (OBS-002).

    Set r.status = FAILED for a completed-but-unsuccessful run. Any exception
    becomes ERROR (or INTERRUPTED for Ctrl-C), is logged as a failure, and
    is re-raised.
    """
    r = _Run(start_run(conn, pipeline, goal))
    try:
        yield r
    except BaseException as e:
        status = INTERRUPTED if isinstance(e, KeyboardInterrupt) else ERROR
        log_failure(conn, r.id, f"exception:{type(e).__name__}", str(e))
        finish_run(conn, r.id, status)
        raise
    else:
        finish_run(conn, r.id, r.status, r.artifact_path)


def reap_stale(conn, older_than_h: float = 1.0) -> list[str]:
    """Mark runs stuck in 'running' longer than the threshold as abandoned."""
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=older_than_h)).isoformat()
    ids = [r[0] for r in conn.execute(
        "SELECT run_id FROM runs WHERE status='running' AND started_at < ?", (cutoff,))]
    for rid in ids:
        log_failure(conn, rid, ABANDONED, f"reaped: still 'running' after {older_than_h}h")
        finish_run(conn, rid, ABANDONED)
    return ids


def start_run(conn, pipeline: str, goal: str) -> str:
    run_id = new_id("run")
    conn.execute(
        "INSERT INTO runs(run_id,pipeline,goal,started_at,status) VALUES (?,?,?,?,?)",
        (run_id, pipeline, goal, now(), "running"),
    )
    conn.commit()
    return run_id


def finish_run(conn, run_id: str, status: str, artifact_path: str | None = None):
    conn.execute(
        "UPDATE runs SET completed_at=?,status=?,artifact_path=? WHERE run_id=?",
        (now(), status, artifact_path, run_id),
    )
    conn.commit()


def log_call(conn, run_id, step, agent, model_id, reasoning, fmt,
             inp, out, latency_ms, status, sample_idx=0) -> str:
    call_id = new_id("call")
    conn.execute(
        """INSERT INTO calls(call_id,run_id,step,agent,model_id,reasoning,fmt,
           input,output,latency_ms,status,sample_idx)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (call_id, run_id, step, agent, model_id, reasoning, fmt,
         inp, out, latency_ms, status, sample_idx),
    )
    conn.commit()
    return call_id


def log_artifact(conn, run_id, path, content) -> str:
    artifact_id = new_id("art")
    h = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
    conn.execute(
        "INSERT INTO artifacts(artifact_id,run_id,path,content_hash,committed_at) VALUES (?,?,?,?,?)",
        (artifact_id, run_id, str(path), h, now()),
    )
    conn.commit()
    return artifact_id
