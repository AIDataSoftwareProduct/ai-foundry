"""Local context graph, evidence index and bounded context packets."""

import argparse
import hashlib
import json
import math
import re
import sqlite3
import time
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from uuid import uuid4

import refresh_decisions as decisions


VAULT = decisions.VAULT
FACTORY = decisions.FACTORY_ROOT
REPO = decisions.CONTEXT.parent
DATABASE = Path(__file__).resolve().parent / ".context/index.sqlite3"
REPORT = VAULT / "Context Graph/Index status.md"
GENERATED_NOTES = {REPORT, VAULT / "Capability map/Latest factory audit.md",
                   VAULT / "Capability map/Vault maintenance.md"}
FOLDERS = {
    "Discovery": "discovery", "Knowledge": "knowledge", "Playbooks": "playbook",
    "Projects": "project", "Agents": "agent", "Capability map": "capability",
    "Actions": "action", "Blockers": "blocker", "Decisions": "decision",
    "Runs": "run", "Inbox": "capture", "Context Graph": "context",
}
ROOT_NOTES = ("Agent Foundry", "Welcome", "Decision register", "Run log", "Foundry details",
              "Notes/Factory operating model", "Notes/Workspace directory")
RELATION = re.compile(r"^\s*-\s*([a-z][a-z0-9_]*)::\s*\[\[([^\]]+)\]\]\s*$")
WIKI = re.compile(r"!?\[\[([^\]]+)\]\]")
EVIDENCE = re.compile(r"(?:agents|local-llm-harness)/[\w./-]+\.(?:jsonl?|md|txt)\b")
WORDS = re.compile(r"[^\W_]+", re.UNICODE)
SCHEMA = """
CREATE TABLE IF NOT EXISTS nodes (
    id TEXT PRIMARY KEY, kind TEXT, title TEXT, source TEXT, body TEXT
);
CREATE TABLE IF NOT EXISTS edges (
    src TEXT REFERENCES nodes(id), dst TEXT REFERENCES nodes(id), relation TEXT, provenance TEXT,
    PRIMARY KEY (src, dst, relation, provenance)
);
CREATE INDEX IF NOT EXISTS incoming ON edges(dst);
CREATE VIRTUAL TABLE IF NOT EXISTS terms USING fts5(id UNINDEXED, title, body);
CREATE TABLE IF NOT EXISTS vectors (
    node TEXT REFERENCES nodes(id), model TEXT, digest TEXT, value TEXT, PRIMARY KEY (node, model)
);
CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT);
"""


def read(path):
    return path.read_text(encoding="utf-8-sig")


def notes():
    for folder in FOLDERS:
        for path in sorted((VAULT / folder).rglob("*.md")):
            if path in GENERATED_NOTES or not path.resolve().is_relative_to(VAULT):
                continue
            if path.relative_to(VAULT).parts[:2] != ("Decisions", "Imported"):
                yield path
    for stem in ROOT_NOTES:
        path = VAULT / (stem + ".md")
        if path.is_file() and path.resolve().is_relative_to(VAULT):
            yield path


def note_kind(path):
    if path.parts[:2] == ("Actions", "Tasks"):
        return "task"
    if path.parts[0] == "Capability map" and len(path.parts) > 2:
        return {"Areas": "capability area", "Capabilities": "capability",
                "Domains": "expert blueprint"}.get(path.parts[1], "note")
    return FOLDERS.get(path.parts[0], "note")


def collect():
    nodes, edges, issues = {}, set(), set()
    aliases = defaultdict(set)
    for path in notes():
        relative = path.relative_to(VAULT)
        key = relative.with_suffix("").as_posix()
        body = read(path)
        heading = re.search(r"^# (.+)$", body, re.M)
        nodes[key] = (note_kind(relative), heading[1] if heading else path.stem,
                      relative.as_posix(), body)
        for alias in (key.casefold(), path.stem.casefold()):
            aliases[alias].add(key)

    for _, events, _ in decisions.SOURCES:
        log = decisions.CONTEXT / events
        for line_number, line in enumerate(read(log).splitlines(), 1):
            if not line.strip():
                continue
            event = json.loads(line)
            key = event["decision_id"]
            origin = f"repo:{log.relative_to(REPO).as_posix()}:{line_number}"
            old = nodes.get(key, ("decision", key, "", ""))
            nodes[key] = ("decision", event.get("title") or old[1], origin, (old[3] + "\n" + line).strip())
            aliases[key.casefold()].add(key)
            aliases[("Decisions/Imported/" + key).casefold()].add(key)
            item = event.get("item")
            if item:
                work = "work:" + item
                nodes[work] = ("work item", item, origin, "")
                edges.add((key, work, "decides", origin))
                if "Projects/Agentic Project OS" in nodes:
                    edges.add((work, "Projects/Agentic Project OS", "belongs_to", origin))
            agent = re.match(r"[a-z][a-z0-9-]*", event.get("agent") or "")
            if agent and "Agents/" + agent[0] in nodes:
                edges.add((key, "Agents/" + agent[0], "concerns_agent", origin))
            for relative in set(EVIDENCE.findall(json.dumps(event.get("evidence") or {}))):
                base = (FACTORY / "Agent-Factory" / "runtimes") if relative.startswith("local-llm-harness/") else REPO
                path = (base / relative).resolve()
                if not path.is_relative_to(base) or not path.is_file():
                    issues.add((key, relative, origin))
                    continue
                evidence = "repo:" + relative
                with path.open(encoding="utf-8-sig", errors="replace") as stream:
                    nodes[evidence] = ("evidence", path.name, path.as_uri(), stream.read(6000))
                edges.add((key, evidence, "supported_by", origin))

    for key, (_, _, source, body) in nodes.items():
        if source.startswith(("repo:", "file:")):
            continue
        if source.startswith("Actions/Tasks/"):
            metadata = body.split("---", 2)
            project = re.search(r"^project:[ \t]*(.+)$", metadata[1], re.M) if len(metadata) == 3 else None
            if project:
                name = project[1].strip()
                if name.startswith('"'):
                    name = json.loads(name)
                elif name.startswith("'"):
                    name = name[1:-1].replace("''", "'")
                if name:
                    target = "Projects/" + name
                    origin = f"{source}:{body[:3 + project.start()].count(chr(10)) + 1}"
                    if target in nodes:
                        edges.add((key, target, "belongs_to", origin))
                    else:
                        issues.add((key, target, origin))
        if source.startswith("Capability map/Domains/"):
            metadata = body.split("---", 2)
            area = re.search(r"^capability_area: ([A-Za-z]+)\s*$", metadata[1], re.M) if len(metadata) == 3 else None
            if area:
                target = "Capability map/Areas/" + area[1]
                origin = f"{source}:{body[:3 + area.start()].count(chr(10)) + 1}"
                if target in nodes:
                    edges.add((key, target, "belongs_to", origin))
                else:
                    issues.add((key, target, origin))
        fence = None
        for number, line in enumerate(body.splitlines(), 1):
            marker = re.match(r"^\s*(" + chr(96) + r"{3,}|~{3,})", line)
            if marker:
                if fence in (None, marker[1][0]):
                    fence = None if fence else marker[1][0]
                continue
            if fence:
                continue
            typed = RELATION.match(line)
            links = [(typed[2], typed[1])] if typed else [(raw, "links_to") for raw in WIKI.findall(line)]
            for raw, relation in links:
                target = raw.split("|", 1)[0].removesuffix(chr(92)).split("#", 1)[0].removesuffix(".md").strip()
                if not target:
                    continue
                matches = {target} if target in nodes else aliases.get(target.casefold(), set())
                origin = f"{source}:{number}"
                if len(matches) == 1:
                    destination = next(iter(matches))
                    if destination != key:
                        edges.add((key, destination, relation, origin))
                elif typed:
                    issues.add((key, target, origin))
    return nodes, edges, issues


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, *args, **kwargs):
        return None


def ollama(endpoint, body=None):
    opener = build_opener(ProxyHandler({}), NoRedirect())
    request = Request("http://127.0.0.1:11434/api/" + endpoint,
                      data=None if body is None else json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    try:
        with opener.open(request, timeout=60) as response:
            return json.load(response)
    except OSError as error:
        raise ValueError(f"Local Ollama {endpoint} unavailable: {error}") from error


def model_key(name):
    tag = name if ":" in name else name + ":latest"
    for model in ollama("tags").get("models", []):
        if tag in (model.get("name"), model.get("model")):
            return tag + "@" + model["digest"]
    raise ValueError(f"{tag} is not installed in local Ollama.")


def embed(name, texts):
    vectors = ollama("embed", {"model": name, "input": texts, "truncate": False}).get("embeddings", [])
    if len(vectors) != len(texts):
        raise ValueError("Unexpected response from the local embedding model.")
    return vectors


def vector_excerpt(title, body):
    excerpt = title + "\n" + body[:1500]
    return excerpt, hashlib.sha256(excerpt.encode()).hexdigest()


def make_vectors(db, nodes, model, version):
    old = {row[0]: (row[1], row[2]) for row in db.execute(
        "SELECT node,digest,value FROM vectors WHERE model=?", (version,))}
    pending, vectors = [], []
    for key, (_, title, _, body) in nodes.items():
        excerpt, digest = vector_excerpt(title, body)
        if key in old and old[key][0] == digest:
            vectors.append((key, version, digest, old[key][1]))
        else:
            pending.append((key, digest, excerpt))
    for start in range(0, len(pending), 8):
        batch = pending[start:start + 8]
        values = embed(model, [row[2] for row in batch])
        vectors.extend((key, version, digest, json.dumps(value))
                       for (key, digest, _), value in zip(batch, values, strict=True))
    return vectors


def connection(create=False):
    if not create and not DATABASE.is_file():
        raise ValueError("Run refresh first.")
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATABASE, timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def project_report(nodes, edges, issues, vector_count):
    lines = ["---", "cssclasses: [foundry-report]", f"graph_nodes: {len(nodes)}", f"graph_links: {len(edges)}",
             f"semantic_vectors: {vector_count}", f"unresolved_links: {len(issues)}", "---", "",
             "# Context index status", "", "[[Agent Foundry|Command center]] · [[Context Graph/Context Graph|Query and refresh]]", "", f"**{len(nodes)}** nodes · **{len(edges)}** links · **{vector_count}** semantic vectors",
             "", "## Recent decision evidence", ""]
    current = [key for key, node in nodes.items() if node[0] == "decision" and node[2].startswith("repo:")]
    for key in sorted(current, key=lambda value: (value.rsplit("-", 2)[-2], value), reverse=True)[:6]:
        lines.append(f"- [[Decisions/Imported/{key}|{key}]] · {nodes[key][1]}")
        for _, target, _, _ in sorted(edge for edge in edges if edge[0] == key and edge[2] == "supported_by"):
            lines.append(f"  - [{nodes[target][1]}]({nodes[target][2]})")
    lines.extend(["", "## Unresolved explicit references", ""])
    lines.extend(f"- {source} → {target} ({where})" for source, target, where in sorted(issues))
    if not issues:
        lines.append("All explicit references resolved.")
    result = "\n".join(lines) + "\n"
    if REPORT.is_file() and read(REPORT) == result:
        return
    pending = REPORT.with_name("." + uuid4().hex + ".tmp")
    pending.write_text(result, encoding="utf-8")
    pending.replace(REPORT)


def refresh(model=None, validator=None):
    nodes, edges, issues = collect()
    serial = json.dumps([sorted(nodes.items()), sorted(edges), sorted(issues)], ensure_ascii=False)
    fingerprint = hashlib.sha256(serial.encode()).hexdigest()
    version = model_key(model) if model else None
    with closing(connection(create=True)) as db:
        db.executescript(SCHEMA)
        state = dict(db.execute("SELECT key,value FROM state"))
        # vault_bridge: embedding talks to Ollama and can take minutes, so it runs here,
        # before the write lock, not inside BEGIN IMMEDIATE where every other writer waits on it.
        vectors = None
        if version and (state.get("fingerprint") != fingerprint or state.get("model") != version):
            vectors = make_vectors(db, nodes, model, version)
        with db:
            db.execute("BEGIN IMMEDIATE")
            state = dict(db.execute("SELECT key,value FROM state"))
            changed = state.get("fingerprint") != fingerprint
            if changed or (version and state.get("model") != version):
                kept_model = version or state.get("model", "")
                if vectors is None:
                    # Keyword-only refresh: keep each stored vector whose note text is unchanged,
                    # instead of dropping the whole semantic index.
                    vectors = [row for row in db.execute(
                        "SELECT node,model,digest,value FROM vectors WHERE model=?", (kept_model,))
                        if row[0] in nodes and vector_excerpt(nodes[row[0]][1], nodes[row[0]][3])[1] == row[2]]
                if changed:
                    db.execute("DELETE FROM vectors")
                    db.execute("DELETE FROM edges")
                    db.execute("DELETE FROM terms")
                    db.execute("DELETE FROM nodes")
                    db.executemany("INSERT INTO nodes VALUES (?,?,?,?,?)",
                                   ((key, *node) for key, node in nodes.items()))
                    db.executemany("INSERT INTO terms VALUES (?,?,?)",
                                   ((key, node[1], node[3]) for key, node in nodes.items()))
                    db.executemany("INSERT INTO edges VALUES (?,?,?,?)", sorted(edges))
                else:
                    db.execute("DELETE FROM vectors")
                db.executemany("INSERT INTO vectors VALUES (?,?,?,?)", vectors)
                db.executemany("INSERT OR REPLACE INTO state VALUES (?,?)",
                               [("fingerprint", fingerprint), ("model", kept_model if vectors else "")])
            count = db.execute("SELECT count(*) FROM vectors").fetchone()[0]
            if validator is not None:
                validator(db)
        decisions.main()
        project_report(nodes, edges, issues, count)
    return fingerprint, count, len(nodes), len(edges), len(issues)


def anchored_results(db, query, limit):
    """Prioritize stable references and expand work-item decision lineage."""
    reference = r"\b[A-Z][A-Z0-9]{1,15}-(?:DEC-\d{8}-)?\d{3,}\b"
    ids = list(dict.fromkeys(re.findall(reference, query.upper())))
    results = {}

    def add(rows):
        for row in rows:
            results.setdefault(row["id"], dict(row))

    projection = "id,title,source,substr(body,1,420) AS excerpt"
    add(db.execute(f"SELECT {projection} FROM nodes WHERE id=? COLLATE NOCASE", (query.strip(),)))
    for identifier in ids:
        add(db.execute(f"SELECT {projection} FROM nodes WHERE id=?", (identifier,)))
    for identifier in ids:
        work = "work:" + identifier
        add(db.execute("""
            SELECT n.id,n.title,n.source,substr(n.body,1,420) AS excerpt
            FROM edges e JOIN nodes n ON n.id=e.src
            WHERE e.dst=? AND e.relation='decides'
            ORDER BY substr(n.id,instr(n.id,'-DEC-')+5,8) DESC,n.id DESC LIMIT ?
        """, (work, limit)))
        add(db.execute(f"SELECT {projection} FROM nodes WHERE id=?", (work,)))
    return results


def search(db, query, limit, model=None):
    if not model:
        tokens = list(dict.fromkeys(WORDS.findall(query)))
        if not tokens:
            return []
        match = " OR ".join('"' + token + '"' for token in tokens)
        ranked = anchored_results(db, query, limit)
        if len(ranked) < limit:
            for row in db.execute("""
                SELECT n.id,n.title,n.source,snippet(terms,2,'[',']','…',25) AS excerpt
                FROM terms JOIN nodes n ON n.id=terms.id WHERE terms MATCH ?
                ORDER BY bm25(terms,0,3,1),n.id LIMIT ?
            """, (match, limit)):
                ranked.setdefault(row["id"], dict(row))
        return list(ranked.values())[:limit]
    rows = list(db.execute("""
        SELECT n.id,n.title,n.source,v.value FROM vectors v JOIN nodes n ON n.id=v.node WHERE v.model=?
    """, (model_key(model),)))
    if not rows:
        raise ValueError(f"No vectors for {model}. Run refresh --model {model}.")
    [target] = embed(model, [query])
    scored = []
    for row in rows:
        result = dict(row)
        vector = json.loads(result.pop("value"))
        norm = math.hypot(*vector) * math.hypot(*target)
        result["cosine"] = sum(a * b for a, b in zip(vector, target, strict=True)) / norm if norm else 0
        scored.append(result)
    return sorted(scored, key=lambda row: (-row["cosine"], row["id"]))[:limit]


def linked(db, key, limit):
    return db.execute("""
        SELECT n.*,e.relation,e.provenance,e.src,e.dst
        FROM edges e JOIN nodes n ON n.id=CASE WHEN e.src=? THEN e.dst ELSE e.src END
        WHERE e.src=? OR e.dst=?
        ORDER BY CASE e.relation WHEN 'supported_by' THEN 0 WHEN 'links_to' THEN 2 ELSE 1 END,
                 n.id,e.relation,e.provenance LIMIT ?
    """, (key, key, key, limit))


def packet(db, key, limit, hops=1):
    def excerpt(row):
        result = dict(row)
        result["excerpt"] = result.pop("body")[:900]
        return result

    seed = db.execute("SELECT * FROM nodes WHERE id=?", (key,)).fetchone()
    if seed is None:
        hits = list(db.execute("SELECT * FROM nodes WHERE title=? COLLATE NOCASE", (key,)))
        if len(hits) != 1:
            raise ValueError("Use a unique title or node ID found by search.")
        seed = hits[0]
    found = []
    seen = {seed["id"]}
    frontier = [seed["id"]]
    for depth in range(1, hops + 1):
        later = []
        for node in frontier:
            for row in linked(db, node, limit * 3):
                if len(found) == limit:
                    return {"seed": excerpt(seed), "neighbors": found}
                if row["id"] in seen:
                    continue
                seen.add(row["id"])
                later.append(row["id"])
                found.append(excerpt(row) | {"hop": depth, "via": node})
        frontier = later
    return {"seed": excerpt(seed), "neighbors": found}


def check(db):
    decision = "LIB-DEC-20261125-001"
    result = packet(db, decision, 24, hops=2)
    expected = {
        ("decides", "work:LIB-007"), ("concerns_agent", "Agents/librarian"),
        ("belongs_to", "Projects/Agentic Project OS"),
        ("supported_by", "repo:agents/librarian/evals/results/20261125T170720Z.json"),
        ("supported_by", "repo:agents/librarian/evals/results/20261125T170801Z.json"),
    }
    missing = expected - {(row["relation"], row["id"]) for row in result["neighbors"]}
    hits = search(db, "Lucene IDF LIB-007", 6)
    if missing or decision not in {row["id"] for row in hits}:
        raise ValueError(f"LIB-007 keyword or lineage regression. Missing edges: {missing}")
    if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
        raise ValueError("SQLite integrity check failed.")
    print("PASS: keyword recall, work-item and agent lineage, before/after eval evidence, SQLite integrity.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("refresh")
    watch = commands.add_parser("watch")
    watch.add_argument("--interval", type=int, default=15)
    lookup = commands.add_parser("search")
    lookup.add_argument("query")
    for command in (build, watch, lookup):
        command.add_argument("--model")
    lookup.add_argument("--limit", type=int, default=8)
    context = commands.add_parser("packet")
    context.add_argument("node")
    context.add_argument("--hops", type=int, choices=(1, 2), default=1)
    context.add_argument("--limit", type=int, default=12)
    commands.add_parser("check")
    args = parser.parse_args()
    if getattr(args, "interval", 2) < 2 or not 1 <= getattr(args, "limit", 12) <= 50:
        parser.error("Use an interval of at least two seconds and a limit between 1 and 50.")
    try:
        if args.command in ("refresh", "watch"):
            while True:
                _, count, nodes, edges, issues = refresh(args.model)
                print(f"{nodes} nodes, {edges} links, {count} vectors, {issues} unresolved explicit references.", flush=True)
                if args.command == "refresh":
                    break
                time.sleep(args.interval)
        else:
            with closing(connection()) as db:
                if args.command == "check":
                    check(db)
                    return
                result = search(db, args.query, args.limit, args.model) if args.command == "search" else packet(db, args.node, args.limit, args.hops)
                print(json.dumps(result, ensure_ascii=True, indent=2))
    except KeyboardInterrupt:
        return
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Context index: {error}\n")


if __name__ == "__main__":
    main()
