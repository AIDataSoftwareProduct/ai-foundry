"""vault_bridge: the typed boundary between the Agent Factory and the Knowledge Factory.

    from vault_bridge import VaultReader, SearchQuery, Outbox, Envelope, NoteProposal, SourceRef

    reader = VaultReader()
    result = reader.search(SearchQuery("why avoid Kuzu", limit=5))
    for hit in result.hits:
        print(hit.provenance.index, hit.id, hit.provenance.source)

    Outbox().submit(Envelope.wrap(NoteProposal(...), from_agent="librarian", run_id="LIB-010-r1"))

Importing this package loads no model client and opens no network connection.
The optional agent-side embedder lives in vault_bridge.embedders.
"""

from .manifest import Manifest
from .materialize import ApplyReport, apply_pending
from .outbox import Outbox
from .reader import VaultReader
from .types import (BridgeError, ClaimDraft, ContextPacket, DecisionProposal, Envelope, Hit,
                    IndexStatus, Neighbor, NoteProposal, Provenance, Relation, RunRecord, SearchMode,
                    SearchQuery, SearchResult, Section, SourceRef, describe_contract, envelope_from_dict,
                    to_dict)

__all__ = [
    "ApplyReport", "BridgeError", "ClaimDraft", "ContextPacket", "DecisionProposal", "Envelope", "Hit",
    "IndexStatus", "Manifest", "Neighbor", "NoteProposal", "Outbox", "Provenance", "Relation", "RunRecord",
    "SearchMode", "SearchQuery", "SearchResult", "Section", "SourceRef", "VaultReader", "apply_pending",
    "describe_contract", "envelope_from_dict", "to_dict",
]
__version__ = "0.1.0"
