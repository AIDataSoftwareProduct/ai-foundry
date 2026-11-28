# architect Pilot: State of the system + Master Plan v1
*Status: pilot output. Date: 2026-06-11. Agent: architect.*

## Current State

The system has a strong written constitution and one proven worker.

- `OWNER_PROFILE.md` defines the user profile clearly: builder-operator-analyst, expert-level technical fluency, provenance required, no consultant voice.
- `ROADMAP.md` defines the kernel, growth loops, and old implementation path.
- `02_Knowledge Library/00_Domain_Map.md` defines a faceted taxonomy for future notes and artifacts.
- `03_Agent_Core/Agents/ROSTER.md` records the pod model, meta layer, and latest Founding Team decisions.
- librarian is the only operational agent-like system, but it still lives as a heavier experiment under `03_Agent_Core/Experiments/Agent_Dex`.
- `.claude/agents/architect.md` now exists as a project-level Claude Code subagent wrapper for architect with read-only tools only.

The OS is no longer an empty-folder concept, but it is not yet an operating team. It has law, map, and one old worker. It does not yet have reliable handoffs.

## Judgment

architect should be first because sequencing is now the bottleneck. The next failure mode is not lack of agent names; it is letting five agents create five incompatible interpretations of the same system.

The Founding Team decision is directionally right. The dependency order needs one correction:

```text
Recorded order:
architect -> librarian_ingest -> librarian -> agent-builder -> librarian_chronicle

architect recommended execution order:
architect -> librarian minimum rebuild -> librarian_ingest inbox pilot -> agent-builder harness -> librarian_chronicle chronicle
```

Reason: librarian_ingest's pilot is "process the inbox end-to-end." End-to-end means the processed research lands somewhere stable, retrievable, and provenance-clean. librarian currently has useful machinery, but its ownership model is outdated: it operates from an experiment folder and has not yet been re-specified under the thin-agent, shared-blackboard law. librarian_ingest can draft briefs before librarian is rebuild, but full inbox processing should wait for a librarian intake contract.

This is not a rejection of librarian_ingest. It is a dependency correction.

## Contradictions

1. `ROADMAP.md` Phase 1 still says the first real agent beyond librarian is `01_Research_Agent`.
2. `ROSTER.md` supersedes that with the Founding Team and architect first.
3. The old empty pod folders imply broad roster buildout; the new team law implies sequential pilots.
4. librarian's current implementation is useful but violates the new thin-agent architecture by combining agent identity, tools, data, docs, and generated DB inside one experiment workspace.
5. The inbox README still points to old destination folders that do not match the current vault structure.

None of these are fatal. They are cleanup gates.

## Master Plan V1

### Phase 1: Activate architect

Status: in progress.

Gate:

- architect has a vault spec.
- architect has a project-level Claude Code wrapper.
- architect has produced this pilot.
- The owner approves, rejects, or modifies the dependency correction above.

### Phase 2: Minimum librarian Re-Knight

Objective: make the blackboard destination stable before librarian_ingest writes into it.

Blueprint for agent-builder:

```yaml
handoff_type: build_blueprint
from: architect
to: agent-builder
objective: Re-spec librarian under the shared-blackboard law without migrating all data yet.
files_to_create_or_change:
  - 03_Agent_Core/Agents/00_Core_Team/librarian/agent.md
  - .claude/agents/librarian.md
  - infra/retrieval/README.md
  - infra/retrieval/librarian_fts_contract.md
constraints:
  - Do not move private corpus data in this step.
  - Treat current Agent_Dex as legacy-operational until migration is explicitly approved.
  - Define retrieval and intake contracts before implementation changes.
acceptance_criteria:
  - librarian spec says it operates the blackboard but does not own it.
  - Shared retrieval interface is documented once in infra.
  - librarian_ingest has a clear destination for research brief handoff.
verification:
  - Read-only review of paths and contracts.
risks:
  - Premature data migration could break the only working capability.
```

### Phase 3: Summon librarian_ingest

Objective: process the real inbox artifacts with provenance.

Scope:

- `01_Inbox/Agentic Knowledge OS Theory.md`
- `01_Inbox/Architecting a World-Class ML_AI Team as a Multi-Agent System_ Specialist Personas and Coordination Protocols.pdf`
- `01_Inbox/compass_artifact_wf-7bea5467-ac24-4c0f-a9f2-bbbb3985e568_text_markdown.md`

librarian_ingest output:

- Research briefs in `02_Knowledge Library/`
- Claim list with source anchors
- Entity candidates for librarian
- Open questions for architect

Gate:

- Every meaningful claim has provenance.
- No conclusions without source basis.
- Briefs are useful to architect without rereading raw artifacts.

### Phase 4: Build The Harness With agent-builder

Objective: turn the team from specs into repeatable invocation.

Blueprint:

```yaml
handoff_type: build_blueprint
from: architect
to: agent-builder
objective: Build the team harness for invoking architect, librarian_ingest, librarian, agent-builder, and librarian_chronicle consistently.
files_to_create_or_change:
  - 03_Agent_Core/Workflows/court_harness/README.md
  - 03_Agent_Core/Workflows/court_harness/handoff_envelopes.md
  - infra/retrieval/
  - .claude/agents/*.md
constraints:
  - No per-agent venvs.
  - No duplicate retrieval logic.
  - No project/project repo code inside agent folders.
acceptance_criteria:
  - Each team agent has an invokable Claude Code wrapper.
  - Handoff envelopes are versioned and consistent.
  - Shared retrieval contract is called by agents, not copied.
```

### Phase 5: Summon librarian_chronicle

Objective: make the history official.

librarian_chronicle first task:

- Backfill the chronicle from git history and today's team work.
- Separate durable decisions from implementation notes.
- Record which contradictions remain open.

Gate:

- The chronicle can answer: what changed, why, who approved it, and what verification exists.

## Two-Week Sequence

1. Day 1: architect pilot approval and dependency decision.
2. Day 1-2: librarian minimum rebuild and retrieval/intake contract.
3. Day 3-5: librarian_ingest inbox pilot over the three real artifacts.
4. Day 6: architect consumes librarian_ingest + librarian outputs and revises Master Plan v2.
5. Day 7-9: agent-builder builds the team harness and shared retrieval interface skeleton.
6. Day 10: librarian_chronicle backfills chronicle and decision log.
7. Day 11-12: Run first full team loop: architect -> librarian_ingest/librarian -> architect -> agent-builder -> librarian_chronicle.
8. Day 13-14: Cleanup roadmap, inbox README, and agent roster paths based on proven flow.

## Gates

architect counts as active only when:

- The owner accepts or modifies its first dependency challenge.
- Its output gives agent-builder enough detail to execute without inventing architecture.
- It names at least one contradiction that was not already resolved.
- It stays read-only.

The team counts as real only when:

- Every member has a pilot artifact.
- At least one artifact moves from raw inbox to processed blackboard to retrieval to plan to build to chronicle.
- The loop is repeatable without relying on chat memory.

## Handoffs

### To librarian

```yaml
handoff_type: retrieval_or_blackboard_request
from: architect
to: librarian
query_or_intake: Define the stable blackboard intake and retrieval contract for librarian_ingest outputs.
scope:
  - processed research briefs
  - claims
  - entities
  - source provenance
expected_entities:
  - agent
  - framework
  - workflow
  - claim
  - source
output_contract: Markdown contract in infra/retrieval plus librarian agent spec.
```

### To librarian_ingest

```yaml
handoff_type: research_request
from: architect
to: librarian_ingest
question: What do the three inbox artifacts imply for the system's agent architecture, knowledge OS design, and implementation priorities?
sources_or_scope: 01_Inbox real artifacts only.
claims_required: key claims, evidence, source anchors, confidence.
provenance_required: true
output_format: research brief plus claim/entity handoff for librarian.
```

### To agent-builder

```yaml
handoff_type: build_blueprint
from: architect
to: agent-builder
objective: Build only what has passed a architect blueprint gate.
first_build: librarian minimum rebuild, then team harness.
constraints:
  - thin agents
  - shared infra
  - no duplicated retrieval
  - no project repos inside agent folders
```

### To librarian_chronicle

```yaml
handoff_type: chronicle_request
from: architect
to: librarian_chronicle
event: Founding Team activation sequence begins.
decision: architect summoned first; architect challenges librarian_ingest-before-librarian for end-to-end processing.
files_changed:
  - .claude/agents/architect.md
  - 03_Agent_Core/Agents/AGENT_SPEC_TEMPLATE.md
  - 03_Agent_Core/Agents/00_Core_Team/
why_it_matters: Prevents a second empty-folder failure by making every team member pilot-gated and contract-bound.
verification: git diff plus owner review.
```

## Risks

- If librarian is fully migrated too early, the only working capability may break.
- If librarian_ingest processes sources before the intake contract exists, research may become another unmanaged note pile.
- If agent-builder builds the harness before handoff envelopes stabilize, code will encode premature assumptions.
- If librarian_chronicle comes last with no interim notes, early founding context may be reconstructed poorly.

## Decision Needed

architect asks the owner to decide one point:

```text
Should the next active summon be librarian_ingest as originally recorded,
or should librarian receive a minimum rebuild first so librarian_ingest's inbox pilot has a stable blackboard target?
```

architect recommendation: minimum librarian rebuild first, then librarian_ingest.

