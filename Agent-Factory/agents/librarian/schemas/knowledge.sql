-- librarian SQLite schema.
-- Source of truth lives in markdown (normalized/*.md, claims.md).
-- This DB is a derived index. Delete knowledge.db, rerun scripts/rebuild.py, identical DB.
-- Readable top to bottom; no ORM, no migrations framework.

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- ============================================================
-- 1. sources : one row per file ingested
-- ============================================================
CREATE TABLE sources (
    source_id     TEXT PRIMARY KEY,          -- slug from filename
    title         TEXT NOT NULL,
    file_path     TEXT NOT NULL,             -- original location (untouched)
    file_type     TEXT NOT NULL,             -- markdown | pdf | txt
    bytes         INTEGER,
    md5           TEXT,                      -- file md5
    content_hash  TEXT,                      -- hash of *normalized text*; catches cross-format dupes
    imported_at   TEXT NOT NULL,
    parsing_status TEXT NOT NULL,            -- ok | partial | failed
    parsing_notes TEXT,                      -- explanation if not 'ok'
    duplicate_of  TEXT REFERENCES sources(source_id)  -- if content_hash matched another row
);

-- ============================================================
-- 2. chunks : a source's normalized text, split for retrieval
-- ============================================================
CREATE TABLE chunks (
    chunk_id      TEXT PRIMARY KEY,          -- {source_id}#{ordinal}
    source_id     TEXT NOT NULL REFERENCES sources(source_id) ON DELETE CASCADE,
    ordinal       INTEGER NOT NULL,
    heading       TEXT,                      -- nearest preceding heading, for context
    text          TEXT NOT NULL,
    char_start    INTEGER,
    char_end      INTEGER
);
CREATE INDEX idx_chunks_source ON chunks(source_id);

-- FTS5 virtual table for keyword/BM25 retrieval over chunks
CREATE VIRTUAL TABLE chunks_fts USING fts5(
    chunk_id UNINDEXED,
    heading,
    text,
    content='chunks',
    content_rowid='rowid',
    tokenize='porter unicode61'
);
-- Triggers keep FTS in sync
CREATE TRIGGER chunks_ai AFTER INSERT ON chunks BEGIN
    INSERT INTO chunks_fts(rowid, chunk_id, heading, text) VALUES (new.rowid, new.chunk_id, new.heading, new.text);
END;
CREATE TRIGGER chunks_ad AFTER DELETE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts, rowid, chunk_id, heading, text) VALUES('delete', old.rowid, old.chunk_id, old.heading, old.text);
END;

-- ============================================================
-- 3. claims : atomic assertions extracted from sources
--    Every claim MUST have provenance; no provenance = failed extraction.
-- ============================================================
CREATE TABLE claims (
    claim_id      TEXT PRIMARY KEY,          -- c-NNNN
    text          TEXT NOT NULL,             -- the claim, rewritten in plain English
    kind          TEXT NOT NULL,             -- fact | recommendation | opinion | warning | question
    source_id     TEXT NOT NULL REFERENCES sources(source_id),
    chunk_id      TEXT REFERENCES chunks(chunk_id),
    evidence_span TEXT NOT NULL,             -- verbatim quote supporting the claim
    confidence    REAL NOT NULL,             -- 0..1, extractor's self-rating
    extractor     TEXT NOT NULL,             -- extractor name or process label
    created_at    TEXT NOT NULL
);
CREATE INDEX idx_claims_source ON claims(source_id);

-- ============================================================
-- 4. entities : people, tools, concepts, frameworks, models, etc.
--    Sub-typed via `kind`. Use metadata JSON for type-specific attributes.
-- ============================================================
CREATE TABLE entities (
    entity_id     TEXT PRIMARY KEY,          -- slug, lowercased, hyphenated
    name          TEXT NOT NULL,
    kind          TEXT NOT NULL,             -- tool | concept | framework | company | person | paper | model | ...
    one_liner     TEXT,
    canonical_url TEXT,
    metadata      TEXT                       -- optional JSON for type-specific fields
);

-- many-to-many: which chunks mention which entities
CREATE TABLE chunk_entity (
    chunk_id      TEXT NOT NULL REFERENCES chunks(chunk_id) ON DELETE CASCADE,
    entity_id     TEXT NOT NULL REFERENCES entities(entity_id),
    PRIMARY KEY (chunk_id, entity_id)
);

-- ============================================================
-- 5. edges : the graph layer
--    Connects entities/claims/sources with typed relations.
--    Edge predicates intentionally stay small and explicit.
-- ============================================================
CREATE TABLE edges (
    edge_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_kind  TEXT NOT NULL,             -- entity | claim | source
    subject_id    TEXT NOT NULL,
    predicate     TEXT NOT NULL,             -- MENTIONS | SUPPORTS | CONTRADICTS | RELATED_TO | PART_OF | USED_FOR | ASKS | DERIVED_FROM
    object_kind   TEXT NOT NULL,
    object_id     TEXT NOT NULL,
    confidence    REAL NOT NULL DEFAULT 1.0,
    source_id     TEXT REFERENCES sources(source_id),  -- which source backs this edge
    notes         TEXT
);
CREATE INDEX idx_edges_subj ON edges(subject_kind, subject_id);
CREATE INDEX idx_edges_obj  ON edges(object_kind, object_id);
CREATE INDEX idx_edges_pred ON edges(predicate);

-- ============================================================
-- Sanity views to spot-check after rebuild
-- ============================================================
CREATE VIEW v_source_summary AS
    SELECT s.source_id, s.title, s.file_type, s.parsing_status,
           (SELECT COUNT(*) FROM chunks  WHERE source_id = s.source_id) AS chunks,
           (SELECT COUNT(*) FROM claims  WHERE source_id = s.source_id) AS claims,
           s.duplicate_of
    FROM sources s;

CREATE VIEW v_orphan_entities AS
    SELECT e.entity_id, e.name
    FROM entities e
    LEFT JOIN chunk_entity ce ON ce.entity_id = e.entity_id
    WHERE ce.entity_id IS NULL;

CREATE VIEW v_contradictions AS
    SELECT subject_id AS claim_a, object_id AS claim_b, notes
    FROM edges
    WHERE predicate = 'CONTRADICTS';

CREATE VIEW v_model_entities AS
    SELECT entity_id,
           name,
           json_extract(metadata, '$.year') AS year,
           json_extract(metadata, '$.parameters') AS parameters,
           json_extract(metadata, '$.model_type_objective') AS model_type_objective,
           json_extract(metadata, '$.training_corpora') AS training_corpora,
           json_extract(metadata, '$.paper.url') AS paper_url
    FROM entities
    WHERE kind = 'model';
