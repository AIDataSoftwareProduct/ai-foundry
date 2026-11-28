# Factory self-assessment

[[Agent Foundry|Command center]] · [[Capability map/Latest factory audit|Latest audit]] · [[Playbooks/Factory audit loop|Run the loop]]

**Verdict.** A useful, manually operated knowledge and agent workbench with one measured self-improvement loop. It is an early agentic OS. My overall maturity judgment is **about 2/4**. This is a rubric score, not a cross-system benchmark.

## Evidence-based rating

Scale: **0** absent, **1** specified or isolated, **2** repeatable with supervision, **3** measured across independent cases with operating controls, **4** sustained improvements and dependable recovery under real workloads.

| Capability | Score | Evidence and gap |
| --- | ---: | --- |
| Knowledge and retrieval | 2/4 | Local lexical and semantic search, source links, typed relations. Small labeled corpus. No measured recall on unseen or large corpora. |
| Context engineering | 2/4 | Bounded context packets with provenance and two-hop lineage. No measured answer quality, context cost or resumable task handoffs across agents. |
| Execution and recovery | 1/4 | Librarian and architect have prior run evidence. The system-wide builder and observability roles are still blueprints. Recovery exists in pieces. |
| Evaluation | 2/4 | Repeatable local keyword, semantic and graph checks. Retrieval ranks and edges are measured. Independent grading, human calibration and outcome evals for actual agent jobs are missing. |
| Learning and decision traceability | 2/4 | Append-only repo decision history, vault decisions, auditable baseline/candidate comparison and proposals. Promotion and generalization still need a person. |
| Production operations | 1/4 | Local index and watcher with live readouts. No managed scheduling, fleet health, durable task queue, budget enforcement or reliability record across runs. |

## Comparison with strong implementations

- **Evaluation.** Mature systems grade task outcomes and trace behavior, separate capability from regression cases, and calibrate graders. Our suite verifies retrieval and provenance on known cases. It does not measure successful product or engineering work. [Anthropic agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
- **Harness.** Strong long-running setups persist task state and use explicit planner, execution, and evaluation handoffs. Our vault and repo preserve records, but no runner reliably carries a full job through those stages. [Anthropic harness design](https://www.anthropic.com/research/harness-design-long-running-apps)
- **Knowledge graph.** Our graph joins evidence-backed notes and decision records and supports bounded neighborhood retrieval. Microsoft GraphRAG also implements corpus-level community summaries and global search. We have no evidence that broader graph inference would improve our actual tasks yet. [Microsoft GraphRAG query engine](https://microsoft.github.io/graphrag/query/overview/)
- **Platform.** Effective internal platforms make a small set of common paths easy to repeat and measure. The first candidate here is research → evidence → decision → evaluated change, with a usable Obsidian entry point. [DORA platform engineering](https://dora.dev/capabilities/platform-engineering/)

## First improvement cycle

The audit found three misses, all tied to explicit decision or work-item routing. I used the recorded identifiers and edges to fix ranking, then reran the same 19 cases on the same corpus. **16/19 → 19/19**, with every prior pass preserved. This is an in-sample regression result. It is not a general retrieval-quality score. [Baseline JSON](file:///C:/Users/Asus/AI%20Foundry/Software-Factory/vault-tools/.audit/runs/20261125T191248.671049Z-f9bd85.json) · [Candidate JSON](file:///C:/Users/Asus/AI%20Foundry/Software-Factory/vault-tools/.audit/runs/20261125T191325.534192Z-b27016.json)

## PM backlog

| Priority | Outcome | How to tell it works |
| --- | --- | --- |
| 1 | Prove useful retrieval outside the examples we used to build it | Have the owner or a separate reviewer label at least 20 real queries spanning the five areas before tuning. Record recall@5 by area and citation correctness on generated answers. |
| 2 | Prove one resumable research-to-decision job | Persist goal, scope, next action, source IDs, acceptance checks and approvals. Stop intentionally, resume in a new process, and have an independent reviewer verify the delivered evidence. |
| 3 | Prove a supervised build-and-evaluate job | Use a single approved project change. Predefine a regression and a stop condition. Compare before/after, retain the logs, and record a decision. |
| 4 | Operate the narrow loop reliably | Collect run durations, terminal states, retry outcomes and repeat failures across real use. Review proposals before widening permissions or promotion authority. |

## What I learned about my own work

I previously treated visual resemblance as a styling issue and verified files before looking at the rendered experience. The owner had to repeat the same critique. The correction was to extract the reference's hierarchy, inspect Obsidian, test drill-downs and record the result in the [[Playbooks/Command center visual playbook]].

I can use workspace evidence, run evaluations and write down what changed during a session. Durable improvement here means better files, retrieval logic, test cases, decisions and handoffs that a later session can use. It does not change my underlying model or give a new session guaranteed memory.

- evaluates:: [[Projects/Agentic Project OS]]
- learns_from:: [[Decisions/KF-DEC-20261126-001]]
- uses:: [[Playbooks/Factory audit loop]]
