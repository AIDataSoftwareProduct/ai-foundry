# Agent Lab

Runtime for workflows launched by the Knowledge Factory command center. Run state, approvals and feedback are stored in data/control.sqlite3. The workbench sends requests through the CLI and reads results. Accepted and rejected decisions are written to the Knowledge Factory vault.

The controller dispatches a fixed set of workflows: librarian search, research brief, context packet, factory audit and harness status. It never interprets request text as a command. Research stays on the local Ollama endpoint, with a bounded retry if a draft fails the source reference check. If model synthesis is unavailable it returns the local source evidence and explains the condition.

Use status to inspect the queue, launch to start an authorized workflow, or submit to ask the owner for approval. Write JSON with capability and text on stdin for launch or submit. The workbench uses the same store for comments, reruns and decisions.

Use report to return independently executed work to the dashboard. Its stdin JSON contains capability, text, summary, output and ok. The workbench labels the result as harness-reported and lets the owner comment or record a decision.


## Vault maintenance

The launcher registry lives in Knowledge Factory/AI Foundry/Workflows. Each workflow has an enabled flag, a runtime ID and an implements link to a capability. Agent Lab validates those records against its registered handlers. Portfolio coverage follows the graph's belongs_to edges and the verified workflow bindings.

Run **Maintain vault** from Command or use the local CLI:

    python "Agent-Factory/runtimes/Agent-Lab/foundry_control.py" watch --once
    python "Agent-Factory/runtimes/Agent-Lab/foundry_control.py" watch --interval 15

The watcher checks the source revision and verified projection checksum and runs when either changes. Each cycle compares the prior result, validates ownership, refreshes the context index, checks lineage and publishes verified coverage. The SQLite run record and a JSON trace capture the result. Invalid source relationships become findings for review. The watcher writes derived vault views, indexes, imported decision cards, runtime state and traces.


## System roadmap

The Roadmap tab shows current state, planned outcome and future capability. Agent Lab stores entries and full revisions in the local control database. Work on agent definitions continues to use the existing agent roadmaps and lifecycle.

Run research from a roadmap card. Its job, evidence and result attach to the same item. Copy the planning brief for a planning agent, or submit a structured implementation plan from the card. The plan requires evidence, a measurable outcome, affected files, implementation steps, acceptance checks and rollback. An explicit owner review advances the reviewed revision to Development ready. Editing the idea or resubmitting a plan reopens review.

The CLI exposes roadmap-add, roadmap-edit, roadmap-research, roadmap-plan, roadmap-approve and roadmap-revise for harness integrations. Send JSON on stdin. Existing-item actions take the item ID as the positional argument and the current revision in the payload.
