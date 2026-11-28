# AI Foundry (rebuild kit)

This public repo lets the owner rebuild AI Foundry (the `Foundry/` layer plus the Knowledge, Agent and Software factories) on a new machine, and documents how it works.
It holds **how the system works**: rules, agent definitions, code, tools, templates, playbooks and the Obsidian vault configuration, plus **documentation**: general knowledge and research notes in Markdown.
It does **not** hold anything personal, runtime state, databases, SQL, vector or graph indexes, run records or archives. Those live only on the laptop (see the GitHub boundary at the top of `.gitignore`). It syncs weekly via `Software-Factory/sync/`.

Start with `AGENTS.md` (rules for every agent), `factory.json` (layer map) and `Knowledge-Factory/index.md` (folder map).

## Restore on a new machine

1. Install Git, Python 3.12+ and [uv](https://docs.astral.sh/uv/). Obsidian is optional, for the vault.
2. Clone into your home folder (code finds the root by `factory.json`, so the folder name is free; the owner uses `C:\Users\<you>\AI Foundry`):

   ```powershell
   git clone https://github.com/AIDataSoftwareProduct/Knowledge-Factory.git "$HOME\AI Foundry"
   ```

3. Run the restore script from the repo root. It creates the empty bucket skeleton, runs `uv sync` in every project with a `pyproject.toml`, and regenerates the agent wrappers:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\Software-Factory\restore.ps1
   ```

4. Put your content back from your own backups (OneDrive, external drive) into the folders listed below.
5. Rebuild the derived indexes:

   ```powershell
   python "Software-Factory/vault-tools/context_index.py" refresh
   ```

   ```powershell
   cd Agent-Factory/agents/librarian; uv run python scripts/rebuild.py
   ```

6. Open `Foundry/Command center` as a vault in Obsidian. Plugins and settings come with the repo.

## What is in this repo

| Path | Holds |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, `index.md` | Shared rules and the folder map |
| `.claude/agents`, `.codex/agents` | Generated agent wrappers (rebuild with `python Software-Factory/agent-tools/gen_wrappers.py`) |
| `Agent-Factory/` | The Agent OS: agent definitions, blueprints, tools, `infra/vault_bridge` (follows its own `.gitignore`) |
| `Knowledge-Factory/1-Projects/` | Project code and project docs (no office documents or run output) |
| `Foundry/Command center/` | Vault config (`.obsidian`), dashboards, `Agents`, `Playbooks`, `Templates`, `Views`, `AI Foundry/Workflows`, `tools/` |
| Bucket `README.md` files | The empty PARA skeleton: `Knowledge-Factory/0-Inbox`, `Knowledge-Factory/2-Areas`, `Knowledge-Factory/3-Resources`, `Knowledge-Factory/5-Archive` |
| `Software-Factory/restore.ps1` | The rebuild script above |

## What is not in this repo (restore from your own backups)

| Path | Why it is local only |
|---|---|
| `Knowledge-Factory/2-Areas/` | CVs and personal details |
| `Knowledge-Factory/3-Resources/Library`, `Media`, `Notes` | Original sources, media, and distilled notes (content) |
| `Knowledge-Factory/0-Inbox/`, `Knowledge-Factory/5-Archive/` contents | Unsorted items, archives and move inventories |
| `Foundry/Command center/` Decisions, Runs, Notes, Projects, Knowledge, etc. | Vault content and run records |
| `Agent-Factory/context/`, `agents/*/data`, `runs`, `evals` results, `OWNER_PROFILE.md` | Runtime state and owner profile |
| `Knowledge-Factory/1-Projects/zeroclaw` | Third-party clone: `git clone https://github.com/zeroclaw-labs/zeroclaw.git Knowledge-Factory/1-Projects/zeroclaw` |
| `.venv`, `*.sqlite`, `*.db`, caches | Rebuilt by `restore.ps1` and the index commands |
| `C:\Users\<you>\Gen Docs\` | Personal, finance and ID documents. Outside the Factory, never in Git |

## History

`Agent-Factory` was previously its own repo (`agentic-project-os`). Its commit history is merged into this repo under `Agent-Factory/`.
