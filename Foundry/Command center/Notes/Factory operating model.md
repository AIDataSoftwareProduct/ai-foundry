# Factory operating model

[[Agent Foundry]] · [Workspace index](file:///C:/Users/Asus/AI%20Foundry/Knowledge-Factory/index.md)

**Knowledge Factory** is the second brain: capture, distill, retrieve, then apply knowledge to a decision or project. Keep the existing PARA buckets plus Inbox and Agents. Inside Obsidian, capture short notes, connect them to their source material, and track what the knowledge helped you do. [Tiago Forte — The PARA Method](https://www.simonandschuster.net/books/The-PARA-Method/Tiago-Forte/9781668045565)

**Software Factory** is the repeatable delivery process for code: issue or brief → acceptance criteria → implementation → review and CI → release → feedback. Keep code, engineering decisions, and release evidence in the corresponding repo. Use the Obsidian project card to link to that work and surface the next action. Use delivery measures once CI or release records can supply them. [DORA — Platform engineering](https://dora.dev/capabilities/platform-engineering/) · [DORA — Delivery performance metrics](https://dora.dev/guides/dora-metrics/)

**Agent Foundry** is the operating view for the integrated Agent OS in `Agent-Factory/`. It surfaces roadmap blockers, agent maturity, decisions, and reviewed runs. The OS retains its established stages and approval gates. Keep full traces and evals with the harness and link to them from a short run record. [Local lifecycle](file:///C:/Users/Asus/AI%20Foundry/Agent-Factory/LIFECYCLE.md) · [Agent tracing](https://developers.openai.com/api/docs/guides/agents-api/tracing)

| Put it here | When to use it |
| --- | --- |
| Workspace `0-Inbox` | New unsorted files. Review the destination before moving. |
| Workspace `1-Projects/<project>` | Working files for a specific outcome (including `local-llm-harness` and `langgraph-council`). Keep product docs and code in the project’s existing structure. |
| Workspace `2-Areas/<area>` | Ongoing responsibilities and sensitive material. |
| Workspace `3-Resources/Library` and `Media` | Original reference material and media. |
| Workspace `3-Resources/Notes` | Shared source-linked research and existing synthesis (including `agentic-os-research`). |
| Workspace `Agent-Factory` | Agent definitions, blueprints, roadmaps, evidence, decisions, and handoffs. |
| Workspace `5-Archive` | Inactive material and the move log. |
| Obsidian `Inbox` and `Notes` | Capture in Inbox, then distill in Notes with links to originals. |
| Obsidian `Projects`, `Agents`, `Blockers`, `Decisions`, `Runs` | One note per record. Link to the underlying work or evidence. |
| Obsidian `Views` and `Templates` | Dashboard queries and reusable note formats. |

Keep siblings such as Software-Factory or Data-Factory for when those files need their own workspace boundary. The existing projects and repos can run their own delivery workflows today.

## How to maintain it

- During triage, turn each inbox item into an actionable project note, ongoing area material, source-linked reference, or archive candidate. Give each active project an outcome and one next action.
- During review, check blockers and approval requests against current roadmaps. Update the card’s date only after checking the source. Review recent runs and promote recurring failures into roadmap ideas with an evidence link.
- Record significant decisions with context, the choice, consequences, and a revisit trigger. Preserve history when a decision is superseded. [Michael Nygard — Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- From the AI Foundry root, run `python "Software-Factory/vault-tools/refresh_decisions.py"` when the Agentic Project OS logs change. It refreshes imported cards by decision ID. Projects, blockers, agents, and runs are maintained through their notes.
- [[Agent Foundry]] uses Dataview JavaScript to populate the factory briefs, domain coverage matrix, and operating pulse from vault notes. Use a tab or search, open any record, and use **Edit** to update project, blocker, or inbox status. **New record** creates a Markdown note in the selected folder. The detailed views still use Obsidian Bases. [Dataview JavaScript](https://blacksmithgu.github.io/obsidian-dataview/api/code-reference/)

## File conventions

Use recognizable project names and descriptive note titles. Use ISO dates in properties and date-prefixed review notes. Use the source’s stable decision ID or run ID when one exists. Link related notes with wikilinks and local files using their file links. Keep review timestamps and source links on operating cards so dated evidence is visible.


## Start from the command center

- **Command** is the startup view. Launch Librarian search, Research brief, Context packet, Factory audit, or Harness status. Runs appear with evidence, comments, and decision history.
- Click **Rerun with feedback** to start another iteration. Research uses the feedback in its next brief. Deterministic checks run the same program and preserve the feedback as review history.
- **Portfolio** is the overview. **Workbench** holds task checkpoints, triage, and handoffs. **System** opens workspace buckets, local reports and maintenance commands.

### Send a proposal from a harness

From the workspace root, send a JSON request to the controller. The dashboard polls the same local run store and shows the proposal for review.

    @{capability="research"; text="What evidence supports the proposed decision?"} |
      ConvertTo-Json -Compress |
      python -X utf8 "Agent-Factory/runtimes/Agent-Lab/foundry_control.py" submit

Available capability keys are research, librarian, packet, audit, and health. Use launch instead of submit to start an explicitly authorized run from a harness. Approval, comments, and decisions are stored in SQLite. Accepted and rejected decisions are projected as vault notes in Decisions/Controller. Research uses the local qwen3.5-32k model and checks source references. The registered workflows retrieve evidence and generate reports or briefs.

### Knowledge Factory and Agent Lab

Knowledge Factory owns the vault, context index, evidence and published decisions. Agent Lab owns execution, workflow allowlists, private run logs and feedback state. Obsidian's launcher calls Agent Lab through its local CLI. Agent Lab reads the relevant indexes and publishes results or proposals back to the workbench. Individual agent definitions and maturity stay in 4-Agents.


### Vault-driven maintenance

Command reads the enabled workflow records in the AI Foundry Workflows folder. Each workflow links to a capability in the ontology. **Maintain vault** reads the current graph and previous run trace, validates ownership and workflow bindings, stages an index refresh, checks lineage before committing, and rebuilds Portfolio coverage. Open [[Capability map/Vault maintenance|the maintenance report]] to inspect the evidence.

The Agent Lab watcher can run a cycle when source notes, decision evidence, or the generated coverage checksum change. Run activity shows completed cycles and findings. Authoritative notes, folder moves and agent-definition changes remain under their existing review rules.
