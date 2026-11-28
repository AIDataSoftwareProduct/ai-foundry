"""Typed contract between agents and the vault.

Everything that crosses the bridge is one of these frozen dataclasses. They
validate on construction, so a malformed request or proposal fails at the
boundary, inside the agent that made it, instead of later inside the vault.

Read side:  SearchQuery -> SearchResult(Hit...), ContextPacket, IndexStatus
Write side: Envelope(payload=NoteProposal | RunRecord | DecisionProposal)

Stdlib only. Nothing here imports a model client, an HTTP library or a framework.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import asdict, dataclass, field, fields, is_dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Mapping, Union

SCHEMA_VERSION = 1
INDEXES = ("graph", "kb")
MAX_LIMIT = 50

_RELATION = re.compile(r"^[a-z][a-z0-9_]*$")
_DECISION_ID = re.compile(r"^[A-Z0-9]+-DEC-\d{8}-\d{3}$")
_AGENT = re.compile(r"^[a-z][a-z0-9-]*$")
_RUN_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
CLAIM_KINDS = ("fact", "recommendation", "opinion", "warning", "question")
RUN_STATUSES = ("ok", "failed", "error", "interrupted", "abandoned", "mixed")


class BridgeError(ValueError):
    """A request or proposal broke the contract."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BridgeError(message)


def _text(value: Any, name: str, max_len: int = 20000, allow_empty: bool = False) -> None:
    _require(isinstance(value, str), f"{name} must be a string")
    _require(allow_empty or bool(value.strip()), f"{name} must not be empty")
    _require(len(value) <= max_len, f"{name} is longer than {max_len} characters")


class Section(str, Enum):
    """The two sections of the vault."""

    KNOWLEDGE = "knowledge"  # Knowledge Factory: what is known
    AGENTS = "agents"        # Agent Factory: who acts and how


class SearchMode(str, Enum):
    KEYWORD = "keyword"
    HYBRID = "hybrid"  # keyword plus vectors the caller already computed


# --------------------------------------------------------------------------- read side
@dataclass(frozen=True)
class Provenance:
    index: str            # graph | kb
    source: str           # vault-relative note path, repo evidence path or library source id
    anchor: str | None    # heading, chunk id or line, when known


@dataclass(frozen=True)
class Hit:
    id: str
    title: str
    kind: str
    excerpt: str
    score: float                      # fused reciprocal-rank score; comparable within one result
    provenance: Provenance
    ranks: Mapping[str, int] = field(default_factory=dict)  # rank in each list that found it


@dataclass(frozen=True)
class SearchQuery:
    text: str
    limit: int = 8
    indexes: tuple[str, ...] = INDEXES
    query_vector: tuple[float, ...] | None = None  # computed by the agent, never by the bridge
    vector_model: str | None = None                 # e.g. "nomic-embed-text:latest@<digest>"

    def __post_init__(self) -> None:
        _text(self.text, "query text", 2000)
        _require(isinstance(self.limit, int) and 1 <= self.limit <= MAX_LIMIT,
                 f"limit must be 1..{MAX_LIMIT}")
        _require(bool(self.indexes) and set(self.indexes) <= set(INDEXES),
                 f"indexes must be a non-empty subset of {INDEXES}")
        _require((self.query_vector is None) == (self.vector_model is None),
                 "query_vector and vector_model go together")
        if self.query_vector is not None:
            _require(len(self.query_vector) > 0, "query_vector must not be empty")


@dataclass(frozen=True)
class SearchResult:
    query: SearchQuery
    hits: tuple[Hit, ...]
    mode: SearchMode
    abstained: tuple[str, ...] = ()   # indexes that declined to answer (librarian LIB-003 rule)
    notes: tuple[str, ...] = ()       # degradations, stale indexes, missing indexes
    elapsed_ms: float = 0.0


@dataclass(frozen=True)
class Neighbor:
    hit: Hit
    relation: str
    hop: int
    via: str


@dataclass(frozen=True)
class ContextPacket:
    seed: Hit
    neighbors: tuple[Neighbor, ...]


@dataclass(frozen=True)
class IndexStatus:
    name: str
    path: str
    exists: bool
    built_at: str | None
    newest_source_at: str | None
    stale: bool | None
    counts: Mapping[str, int] = field(default_factory=dict)


# --------------------------------------------------------------------------- write side
@dataclass(frozen=True)
class SourceRef:
    ref: str                 # vault-relative path, repo path, URL or library source id
    anchor: str | None = None

    def __post_init__(self) -> None:
        _text(self.ref, "source ref", 500)


@dataclass(frozen=True)
class Relation:
    relation: str            # typed relation name, e.g. supports, concerns, uses
    target: str              # a node id in the graph index, e.g. "Agents/librarian"

    def __post_init__(self) -> None:
        _require(isinstance(self.relation, str) and bool(_RELATION.match(self.relation)),
                 f"relation {self.relation!r} must match {_RELATION.pattern}")
        _text(self.target, "relation target", 300)
        _require("]]" not in self.target and "\n" not in self.target, "relation target is malformed")


@dataclass(frozen=True)
class ClaimDraft:
    text: str
    kind: str
    source: SourceRef
    confidence: float

    def __post_init__(self) -> None:
        _text(self.text, "claim text", 2000)
        _require(self.kind in CLAIM_KINDS, f"claim kind must be one of {CLAIM_KINDS}")
        _require(isinstance(self.confidence, (int, float)) and 0 <= self.confidence <= 1,
                 "claim confidence must be 0..1")


@dataclass(frozen=True)
class NoteProposal:
    """Distilled knowledge an agent wants added. Lands in the review queue, not in Notes."""

    title: str
    summary: str
    body_md: str
    sources: tuple[SourceRef, ...]
    claims: tuple[ClaimDraft, ...] = ()
    relations: tuple[Relation, ...] = ()
    KIND = "note_proposal"

    def __post_init__(self) -> None:
        _text(self.title, "title", 200)
        _text(self.summary, "summary", 1000)
        _text(self.body_md, "body_md", 50000, allow_empty=True)
        _require(len(self.sources) >= 1, "a note proposal needs at least one source")


@dataclass(frozen=True)
class RunRecord:
    """What an agent run did. Agent Factory fact, projected into the vault's Runs view."""

    run_id: str
    agent: str
    status: str
    summary: str
    work_item: str | None = None
    evidence: tuple[SourceRef, ...] = ()
    metrics: Mapping[str, float] = field(default_factory=dict)
    KIND = "run_record"

    def __post_init__(self) -> None:
        _require(isinstance(self.run_id, str) and bool(_RUN_ID.match(self.run_id)), "run_id is malformed")
        _require(isinstance(self.agent, str) and bool(_AGENT.match(self.agent)), "agent is malformed")
        _require(self.status in RUN_STATUSES, f"status must be one of {RUN_STATUSES}")
        _text(self.summary, "summary", 1000)
        for key, value in self.metrics.items():
            _require(isinstance(key, str) and isinstance(value, (int, float)), "metrics must map str to number")


@dataclass(frozen=True)
class DecisionProposal:
    """A decision an agent proposes. The owner promotes it through LIFECYCLE.md."""

    decision_id: str
    title: str
    context: str
    decision: str
    evidence: tuple[SourceRef, ...]
    alternatives: str = ""
    revisit: str = ""
    KIND = "decision_proposal"

    def __post_init__(self) -> None:
        _require(isinstance(self.decision_id, str) and bool(_DECISION_ID.match(self.decision_id)),
                 "decision_id must look like LIB-DEC-20261126-001")
        _text(self.title, "title", 200)
        _text(self.context, "context", 5000)
        _text(self.decision, "decision", 5000)
        _require(len(self.evidence) >= 1, "a decision proposal needs evidence")


Payload = Union[NoteProposal, RunRecord, DecisionProposal]
PAYLOADS: dict[str, type] = {cls.KIND: cls for cls in (NoteProposal, RunRecord, DecisionProposal)}


@dataclass(frozen=True)
class Envelope:
    kind: str
    from_agent: str
    run_id: str
    payload: Payload
    envelope_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    created: str = field(default_factory=_now)
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.kind in PAYLOADS, f"kind must be one of {sorted(PAYLOADS)}")
        _require(isinstance(self.payload, PAYLOADS[self.kind]), f"payload does not match kind {self.kind}")
        _require(isinstance(self.from_agent, str) and bool(_AGENT.match(self.from_agent)), "from_agent is malformed")
        _require(isinstance(self.run_id, str) and bool(_RUN_ID.match(self.run_id)), "run_id is malformed")
        _require(bool(re.fullmatch(r"[0-9a-f]{32}", self.envelope_id)), "envelope_id must be 32 hex characters")
        _require(self.schema_version == SCHEMA_VERSION, f"schema_version must be {SCHEMA_VERSION}")

    @classmethod
    def wrap(cls, payload: Payload, *, from_agent: str, run_id: str) -> "Envelope":
        return cls(kind=payload.KIND, from_agent=from_agent, run_id=run_id, payload=payload)


# --------------------------------------------------------------------------- JSON
def to_dict(obj: Any) -> Any:
    """Dataclass/enum tree -> plain JSON-ready values."""
    if is_dataclass(obj):
        return {k: to_dict(v) for k, v in asdict(obj).items()}
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, (list, tuple)):
        return [to_dict(v) for v in obj]
    if isinstance(obj, Mapping):
        return {k: to_dict(v) for k, v in obj.items()}
    return obj


def _refs(items: Any, name: str) -> tuple[SourceRef, ...]:
    _require(isinstance(items, list), f"{name} must be a list")
    out = []
    for item in items:
        _require(isinstance(item, Mapping), f"each {name} entry must be an object")
        out.append(SourceRef(ref=item.get("ref"), anchor=item.get("anchor")))
    return tuple(out)


def _only(data: Mapping[str, Any], cls: type, extra: tuple[str, ...] = ()) -> None:
    allowed = {f.name for f in fields(cls)} | set(extra)
    unknown = set(data) - allowed
    _require(not unknown, f"unknown fields for {cls.__name__}: {sorted(unknown)}")


def payload_from_dict(kind: str, data: Mapping[str, Any]) -> Payload:
    _require(isinstance(data, Mapping), "payload must be an object")
    if kind == NoteProposal.KIND:
        _only(data, NoteProposal)
        claims = []
        for c in data.get("claims", []):
            _require(isinstance(c, Mapping), "each claim must be an object")
            claims.append(ClaimDraft(text=c.get("text"), kind=c.get("kind"),
                                     source=_refs([c.get("source") or {}], "claim source")[0],
                                     confidence=c.get("confidence")))
        relations = []
        for r in data.get("relations", []):
            _require(isinstance(r, Mapping), "each relation must be an object")
            relations.append(Relation(relation=r.get("relation"), target=r.get("target")))
        return NoteProposal(title=data.get("title"), summary=data.get("summary"),
                            body_md=data.get("body_md", ""), sources=_refs(data.get("sources", []), "sources"),
                            claims=tuple(claims), relations=tuple(relations))
    if kind == RunRecord.KIND:
        _only(data, RunRecord)
        return RunRecord(run_id=data.get("run_id"), agent=data.get("agent"), status=data.get("status"),
                         summary=data.get("summary"), work_item=data.get("work_item"),
                         evidence=_refs(data.get("evidence", []), "evidence"),
                         metrics=dict(data.get("metrics", {})))
    if kind == DecisionProposal.KIND:
        _only(data, DecisionProposal)
        return DecisionProposal(decision_id=data.get("decision_id"), title=data.get("title"),
                                context=data.get("context"), decision=data.get("decision"),
                                evidence=_refs(data.get("evidence", []), "evidence"),
                                alternatives=data.get("alternatives", ""), revisit=data.get("revisit", ""))
    raise BridgeError(f"kind must be one of {sorted(PAYLOADS)}")


def envelope_from_dict(data: Mapping[str, Any]) -> Envelope:
    _require(isinstance(data, Mapping), "envelope must be an object")
    _only(data, Envelope)
    kind = data.get("kind")
    payload = payload_from_dict(kind, data.get("payload"))
    extra = {k: data[k] for k in ("envelope_id", "created", "schema_version") if k in data}
    return Envelope(kind=kind, from_agent=data.get("from_agent"), run_id=data.get("run_id"),
                    payload=payload, **extra)


def describe_contract() -> dict[str, Any]:
    """Machine-readable summary of the write contract, for agents and docs."""
    def shape(cls: type) -> dict[str, str]:
        return {f.name: str(f.type) for f in fields(cls)}

    return {
        "schema_version": SCHEMA_VERSION,
        "envelope": shape(Envelope),
        "payloads": {kind: shape(cls) for kind, cls in PAYLOADS.items()},
        "claim_kinds": list(CLAIM_KINDS),
        "run_statuses": list(RUN_STATUSES),
        "read": {"SearchQuery": shape(SearchQuery), "Hit": shape(Hit), "Provenance": shape(Provenance)},
    }
