# Factory architecture

## How the factories fit together

| Factory | Work enters as | Work leaves as |
| --- | --- | --- |
| Knowledge | Questions, source material, or observations | Source-linked notes, reusable explanations, context packets |
| Research | A scoped question and source criteria | Cited findings, counterevidence and a list of unknowns |
| Software | Approved brief with acceptance criteria | Code and test evidence in the project repo, plus a release or handoff |
| Data | Data question or product requirement | Data contract, checked dataset or pipeline, lineage and quality evidence |
| Decision | Evidence and a choice to make | Approved or rejected option, rationale, revisit trigger, successor if superseded |
| Evaluation | A candidate, baseline and acceptance criteria | Reproducible result, regression verdict and follow-up |
| AI Foundry | Capability gap or measured failure | Skill or agent blueprint, eval tasks, run evidence, decision, next iteration |

Use Forte's capture, organize, distill and express cycle for information. Use DORA's concept of a repeatable platform path for software, adapted to the local repo and current version-control rules. [Forte Labs](https://fortelabs.com/blog/basboverview/) · [DORA platform engineering](https://dora.dev/capabilities/platform-engineering/)

## Graph and context harness

Markdown and repo artifacts are authoritative. SQLite is a disposable text and relationship index. Store explicit evidence-backed edges before introducing machine-extracted relations. For a task, retrieve exact terms or semantic candidates, expand around relevant decision/project nodes, and pass only a bounded packet with provenance. Evaluate retrieval recall and evidence quality before adding community summaries or another database. [SQLite FTS5](https://www.sqlite.org/fts5.html) · [Microsoft GraphRAG](https://microsoft.github.io/graphrag/) · [Anthropic context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)

The execution harness owns task state, tool access, timeout and event capture. The packet builder owns context selection. Research and design may repeat as evidence changes. Execution follows an approved blueprint with a named writer. The evaluation runner records a reproducible verdict. An updater can refresh indexes and propose changes from eval failures, while approval and decision promotion follow the existing lifecycle. [Harness design](https://www.anthropic.com/research/harness-design-long-running-apps) · [Agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

## Skills and domain experts

A domain profile defines the questions an expert can answer, its required evidence, and its output contract. A playbook records how a repeatable task works. Promote a tested playbook to a deployable skill with a concise entry file and loaded-on-demand references. Apply the same eval cases when the harness or model changes. [Agent Skills specification](https://agentskills.io/specification)

## Build order

1. **Working foundation.** Stable records, typed evidence links, read-only local indexing, packet export, decision import, and repeatable lineage checks.
2. **Retrieval pilot.** Benchmark keyword and local semantic search against the same labeled questions. Expand graph hops only when they improve source coverage.
3. **Capability pilot.** Select one domain workflow, assign a proposed expert role and playbook, and test tasks with objective expected outputs before promoting a skill.
4. **Controlled improvement loop.** Capture runs and grader versions, compare before/after, record decisions, and queue the next experiment. Automate derived projections and review proposals first.

- specifies:: [[Context Graph/Context Graph]]
- specifies:: [[Capability map/Domain capabilities]]
- uses:: [[Playbooks/Build and evaluate]]
