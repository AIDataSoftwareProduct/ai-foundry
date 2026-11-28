# vault_bridge

The typed boundary between the **Agent Factory** (`Agent-Factory/`) and the
**Knowledge Factory** (`Foundry/Command center/`, `Knowledge-Factory/3-Resources/Notes`, the librarian
corpus). Agents read and write knowledge only through this package.

- **Read:** `VaultReader().search(SearchQuery(...))`, `.packet(id)`, `.status()`.
  Read-only (`mode=ro`), no model or network calls, one ranking over the graph
  index and the librarian corpus (reciprocal rank fusion, k=60). Each index is
  ranked by its owner's own code, loaded in-process.
- **Write:** `Outbox().submit(Envelope.wrap(payload, from_agent=..., run_id=...))`.
  Payloads: `NoteProposal`, `RunRecord`, `DecisionProposal`. One writer,
  `apply_pending()`, projects them into `Foundry/Command center/Inbox/Proposed` and
  `Foundry/Command center/Runs`. Nothing reaches Notes or Decisions without the owner.
- **Semantic search:** the agent embeds the query itself
  (`vault_bridge.embedders.OllamaEmbedder`, 3 s budget) and passes
  `query_vector` + `vector_model`. No vector means keyword search, and the
  result's `mode` says which ran.
- **Paths:** `vault_bridge/manifest.py` defaults, overridable by `vault.json` at
  the Factory root. Move a folder by editing the manifest, not the agents.

```bash
# from Agent-Factory/infra/vault_bridge
uv run python -m vault_bridge status
uv run python -m vault_bridge search "why avoid Kuzu" --json
uv run python -m vault_bridge packet LIB-DEC-20261125-001
uv run python -m vault_bridge contract           # the write contract as JSON
uv run python -m vault_bridge apply --dry-run    # preview pending envelopes
uv run python -m unittest discover -s tests      # hermetic tests
KF_ROOT=C:/Users/Asus/Knowledge-Factory uv run python -m unittest discover -s tests   # + live read-only checks
```

From another project: `sys.path.insert(0, "<Factory>/Agent-Factory/infra/vault_bridge")`,
or `uv add --editable ../../Agent-Factory/infra/vault_bridge`.

Stdlib only, Python 3.10+.
