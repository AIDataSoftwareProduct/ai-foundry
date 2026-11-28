# T2: Agent Components and Agent Paradigms (as of Nov 2026)

Evidence tags: **[evidence]** = published measurement, paper or reproducible result; **[practitioner report]** = experience report from a team or engineer; **[opinion/vendor]** = position or claim from a vendor about its own product. Vendor engineering posts that report internal evals are tagged [vendor eval], meaning measured but not independently checked.

## TL;DR

- **An agent is a model calling tools in a loop until it reaches a stopping condition.** Everything else is plumbing around that loop: context, memory, tools, permissions, evals. This definition comes from Anthropic, and Willison adopted it ([Willison](https://simonwillison.net/2025/Sep/18/agents/)). If a "system" never runs a loop that executes tools, it is not an agent. It is a prompt.
- **Context is the scarce resource, and more context is not better.** Performance drops as input grows ("context rot") [evidence: [Chroma](https://trychroma.com/research/context-rot)]. In one study, repo-level AGENTS.md files did not improve coding-agent success and raised cost by more than 20% [evidence: [Gloaguen et al. 2026](https://arxiv.org/abs/2602.11988)]. Adding more markdown can make an agent worse.
- **The harness matters roughly as much as the model.** Changing only the scaffold has moved benchmark scores by 6 to 10 points [evidence/practitioner: [Anthropic infra noise](https://www.anthropic.com/engineering/infrastructure-noise), [Scaffold Effect, arXiv 2605.23950](https://arxiv.org/html/2605.23950)]. "Harness engineering" (OpenAI, Feb 2026) recasts the engineer's job as building environments and feedback loops ([OpenAI](https://openai.com/index/harness-engineering/)).
- **Multi-agent setups pay off only for wide, parallel, read-heavy work.** Anthropic's research system scored +90.2% over a single agent but used about 15x the tokens of chat [vendor eval: [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)]. Cognition's 2026 update says that systems with many parallel writers still fail, and that the pattern that works is many contributors with a single writer ([Cognition](https://cognition.ai/blog/multi-agents-working)).
- **An agent "learns" only when a measured signal changes something that persists.** That means eval-gated changes to prompts, skills or tools, memory that is written and later read, or optimisation in the GEPA/DSPy style [evidence: [GEPA, ICLR 2026](https://arxiv.org/abs/2507.19457)]. Reflection with no external feedback is unreliable [evidence: Huang et al. 2023, summarised in [Reflexion limits](https://arxiv.org/pdf/2303.11366)]. Persona files that nobody measures are theatre.

---

## 1. Components

### 1.1 Model
- **What it is:** The reasoning engine that picks the next action.
- **Design options:**
  - One frontier model for everything.
  - Routing: a cheap model for simple steps and a frontier model for planning, or a lead/subagent split. Anthropic pairs an Opus lead with Sonnet subagents ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)).
  - Local vs cloud: local gives privacy and cost control but is weaker at long-horizon tool use.
- **Key fact [vendor eval]:** In Anthropic's research system, token usage alone explained 80% of performance variance. Upgrading the model was worth more than doubling the token budget ([same source](https://www.anthropic.com/engineering/multi-agent-research-system)).
- **Real vs cosmetic:**
  - **Real:** Model choice is recorded per run, cost and latency are logged, and a model swap is re-run against the eval set.
  - **Cosmetic:** A config file names a model that nothing calls programmatically, or "routing" exists only as prose in a prompt.

### 1.2 Context layer (context engineering)
- **What it is:** Everything in the window: system prompt, instruction files (CLAUDE.md/AGENTS.md), tool definitions, retrieved docs, message history.
- **Goal:** Anthropic defines it as finding "the smallest possible set of high-signal tokens" ([Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).
- **Techniques:**
  - *Just-in-time loading:* Keep identifiers such as file paths and let the agent pull content with tools, rather than pre-stuffing the window.
  - *Compaction:* Summarise history near the limit.
  - *Context editing / tool-result clearing:* Anthropic reports an 84% token reduction in a 100-turn eval [vendor eval: [Anthropic](https://www.anthropic.com/news/context-management)].
  - *Progressive disclosure via Skills:* Only name and description load at startup. The SKILL.md body and bundled files load on demand ([Anthropic Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), [agentskills.io](https://agentskills.io/)).
  - *Code-execution access to MCP tools:* One workflow went from 150k to 2k tokens. That is a single example, not a benchmark [vendor eval: [Anthropic](https://www.anthropic.com/engineering/code-execution-with-mcp)].
- **Context rot:**
  - 18 models degraded as input grew, even on simple tasks, and distractors made it worse [evidence: [Chroma](https://trychroma.com/research/context-rot)].
  - Caveat: Chroma sells retrieval, so it has an interest in this result.
- **Instruction files:**
  - LLM-generated AGENTS.md files hurt performance. Human-written ones helped slightly. Both raised cost by more than 20%. The authors recommend "minimal requirements" only [evidence: [arXiv 2602.11988](https://arxiv.org/abs/2602.11988)].
- **Real vs cosmetic:**
  - **Real:** Token counts per turn are measurable, instruction files are short and tested, and skills load conditionally.
  - **Cosmetic:** Thousands of lines of always-loaded persona and "rules" files that nobody has ablated.

### 1.3 Memory
- **Taxonomy:**
  - *Working/short-term:* The conversation itself ([Willison](https://simonwillison.net/2025/Sep/18/agents/)).
  - *Episodic:* Logs of past runs.
  - *Semantic:* Facts about the user or domain.
  - *Procedural:* How to do things, i.e. skills, prompts, code.
- **Storage options:**
  - *Files:* Anthropic's memory tool is a client-side file directory ([docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)).
  - *Vector stores and graph stores:* e.g. Mem0, Zep.
  - *Progress file + git:* For long-running agents, a progress log and git history serve as cross-session memory ([Anthropic harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).
- **Evidence on which storage works:**
  - A plain filesystem agent scored 74.0% on LoCoMo, against 68.5% for Mem0's graph variant [vendor eval: [Letta](https://www.letta.com/blog/benchmarking-ai-agent-memory)].
  - Memory benchmarks are poorly reproduced. Vendor numbers conflict, and long-context GPT-5-mini beat a Mem0 fact store on recall in one paper [evidence/contested: [arXiv 2603.04814](https://arxiv.org/html/2603.04814)].
  - Combining the memory tool with context editing gave +39% over baseline [vendor eval: [Anthropic](https://www.anthropic.com/news/context-management)].
- **Design decisions:**
  - *Write policy:* Who writes, when, and with what schema (the agent, a hook, a human reviewer).
  - *Curation:* Deduplication, conflict resolution, staleness.
  - *Forgetting:* TTL, consolidation passes, deleting superseded facts.
- **Real vs cosmetic:**
  - **Real:** Memory entries have timestamps written by runs, are read back by later runs, and you can show a run whose behaviour depended on a stored item.
  - **Cosmetic:** A "memory.md" that a human edits by hand and nothing reads, or a vector DB with no retrieval-quality test.

### 1.4 Tools
- **Design principles:**
  - Tools are the contract between the agent and the world.
  - Prefer a few high-leverage, non-overlapping tools with clear names.
  - Return meaningful, token-efficient output, with pagination, truncation and a concise/detailed `response_format`.
  - Iterate on tool descriptions with evals.
  - Source: [Anthropic, Writing tools](https://www.anthropic.com/engineering/writing-tools-for-agents).
- **MCP:** The standard protocol for exposing tools. Its weak points are bloated tool definitions in context and supply-chain/poisoning risk.
- **Permissions and sandboxing:**
  - Allow/deny/ask rules, permission modes (default, plan, acceptEdits, bypass), and PreToolUse hooks that deterministically block calls ([Claude Code hooks](https://code.claude.com/docs/en/hooks)).
  - Containers or VMs for code execution.
- **Tool-output budgets:** Cap and truncate results, and clear old results ([context management](https://www.anthropic.com/news/context-management)).
- **Real vs cosmetic:**
  - **Real:** Tools execute code or API calls and return structured results, failures are logged, and permissions are enforced by the runtime.
  - **Cosmetic:** "Tools" described in markdown ("You have access to a research tool") with no implementation behind them.

### 1.5 Control loop, planning, state, stopping
- **Loop:** Observe, decide, act, append the result, repeat.
- **Planning options:**
  - Implicit (ReAct-style interleaving).
  - Explicit to-do lists the agent maintains.
  - Plan-then-execute with human approval.
- **12-factor agents:**
  - Factor 3 is "own your context window" and Factor 8 is "own your control flow."
  - The application, not the framework, should own the loop, retries, approval gates and budget ceilings.
  - Source: [HumanLayer](https://www.humanlayer.com/blog/12-factor-agents) [practitioner report].
- **State:**
  - Durable checkpoints let a run resume after a crash or a human pause ([LangGraph durable execution](https://docs.langchain.com/oss/python/langgraph/durable-execution)).
  - Temporal argues that checkpointing alone is not full durable execution [opinion/vendor: [Temporal](https://temporal.io/blog/temporal-langgraph-plugin-durable-execution)].
- **Stopping criteria:** Task verified (tests pass), budget exhausted, max turns reached, human stop, or no progress for N steps.
- **Long-running pattern:** One feature per session, then verify, commit, update the progress file, and stop ([Anthropic harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).
- **Real vs cosmetic:**
  - **Real:** There is executable loop code or a harness, with explicit max-turn and budget limits and a verification step.
  - **Cosmetic:** A markdown "workflow" that lists steps a human is expected to paste through.

### 1.6 Evals and observability (the improvement engine)
- **Building blocks:**
  - Traces: every model call, tool call, token count and cost.
  - Golden tasks with known-good outcomes.
  - Capability evals that later graduate into regression evals.
- **Grading guidance:**
  - Grade outcomes over step sequences.
  - Use LLM-as-judge only with concrete rubrics calibrated against human labels.
  - Source: [Anthropic, Demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).
- **Practitioner method:**
  - Start with error analysis of real traces.
  - Prefer binary pass/fail over 1-5 scales.
  - Measure judge TPR/TNR against human labels.
  - Source: [Hamel Husain FAQ](https://hamel.dev/blog/posts/evals-faq/) [practitioner report].
- **Off-the-shelf judges:** They agree with domain experts only about 64-68% of the time [secondary, indicative: [Splunk](https://www.splunk.com/en_us/blog/learn/llm-judge-vs-human-evaluation.html)].
- **Real vs cosmetic:**
  - **Real:** An eval set lives in the repo, runs by script, and has dated result files, and changes are compared before and after.
  - **Cosmetic:** "Quality criteria" in a prompt, or a self-graded "confidence score."

### 1.7 Guardrails and human-in-the-loop
- **Prompt injection:**
  - Any agent with private data, untrusted input and an exfiltration channel (the "lethal trifecta") is exploitable.
  - The reliable fix is to remove one leg. Guardrails that stop 95% of attacks are "a failing grade."
  - Sources: [Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) [practitioner report], also [Fowler](https://martinfowler.com/articles/agentic-ai-security.html).
- **HITL mechanisms:**
  - Interrupts or approval gates before irreversible actions ([LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)).
  - Permission prompts.
  - Plan approval.
- **Real vs cosmetic:**
  - **Real:** Enforced by code (hooks, sandbox, network egress rules).
  - **Cosmetic:** "Never do X" written in a prompt. That is a request to the model, not a control.

---

## 2. Paradigms

### 2.1 The agent loop (ReAct / tool calling)
- **Definition:** A model plus tools in a loop toward a goal ([Willison](https://simonwillison.net/2025/Sep/18/agents/); [Anthropic, Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)).
- **Use when:** The path cannot be predicted in advance, but success can be checked (tests, verifiable answers).
- **Failure modes:**
  - Loops that never converge.
  - Context bloat from tool output.
  - Compounding errors.
  - Premature "done."
- **Frameworks:** Claude Agent SDK, OpenAI Agents SDK, smolagents, or roughly 50 lines of raw API code.

### 2.2 Workflows and graph orchestration
- **Anthropic's distinction:** Workflows follow predefined code paths. Agents direct their own process.
- **Five workflow patterns:**
  - Prompt chaining.
  - Routing.
  - Parallelization (sectioning or voting).
  - Orchestrator-workers.
  - Evaluator-optimizer.
- **Advice:** Start with the simplest solution and add agency only when it demonstrably helps ([Anthropic](https://www.anthropic.com/engineering/building-effective-agents)).
- **Implementation:** LangGraph models these as state machines with checkpoints and interrupts ([LangGraph docs](https://docs.langchain.com/oss/python/langgraph/durable-execution)).
- **Use when:** Steps are known, auditability matters, and processes are long-running or need resumption.
- **Failure modes:**
  - Rigid graphs that break on unseen inputs.
  - Framework abstraction hiding prompts. 12-factor warns against this.

### 2.3 Harness engineering
- **Definition:** The harness is everything around the model: loop, tools, permissions, hooks, subagents, skills, context management, sandbox, verification. Claude Code, Codex and the Agent SDK are harnesses.
- **Origin:** OpenAI's Feb 2026 post describes a roughly 1M-LOC product built by Codex with engineers designing environments and feedback loops ([OpenAI](https://openai.com/index/harness-engineering/), [InfoQ](https://www.infoq.com/news/2026/02/openai-harness-engineering-codex)) [vendor/practitioner report].
- **Evidence that the harness moves results:**
  - Resource configuration alone shifted Terminal-Bench 2.0 by 6 points [vendor eval: [Anthropic](https://www.anthropic.com/engineering/infrastructure-noise)].
  - Changing only the scaffold reportedly lifted Terminal-Bench 2 pass@1 from 69.7 to 77.0. A position paper argues that agent scores are invalid for comparison unless the harness is disclosed [practitioner/preprint, not verified in full: [arXiv 2605.23950](https://arxiv.org/html/2605.23950)].
- **Harness levers:**
  - Hooks: deterministic shell or HTTP actions at lifecycle points, such as PreToolUse blocking.
  - Subagents: isolated context windows.
  - Skills: progressive disclosure.
  - Permission modes.
  - Source: [Claude Code hooks](https://code.claude.com/docs/en/hooks).
- **Failure modes:**
  - Over-configuration: prompt files nobody has ablated, too many MCP tools.
  - Harness drift as the model changes underneath it.

### 2.4 Context engineering as a paradigm
- **Thesis:** Reliability comes from controlling exactly what is in the window at each step ([Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).
- **12-factor agents:** "Own your prompts / context window / control flow" ([HumanLayer](https://www.humanlayer.com/blog/12-factor-agents)).
- **Cognition (2025):**
  - Share full context and traces. Every action carries implicit decisions.
  - Subagents that receive only a summary make conflicting choices.
  - Source: [Cognition](https://cognition.ai/blog/dont-build-multi-agents) [practitioner report].
- **Failure modes:**
  - Treating context engineering as "write more instructions."
  - Compaction that drops critical details.

### 2.5 Multi-agent vs single agent
- **Evidence:**
  - Anthropic: lead plus parallel subagents gave +90.2% on an internal breadth-first research eval.
  - Agents use about 4x the tokens of chat. Multi-agent uses about 15x.
  - Only worth it when task value justifies the cost. Poor fit for tightly coupled tasks such as most coding.
  - Source: [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system) [vendor eval].
- **Cognition (Apr 2026 update):**
  - Works: many agents contribute intelligence (search, review) while writes stay single-threaded.
  - Still fails: parallel-writer swarms.
  - A clean-context reviewer worked better than the coder reviewing itself.
  - Source: [Cognition](https://cognition.ai/blog/multi-agents-working) [practitioner report].
- **Use when:** Work is parallelisable, read-heavy and high-value. Isolating context, e.g. a subagent that returns a short summary, is the main real benefit.
- **Failure modes:**
  - Token blowup.
  - Inconsistent decisions.
  - Coordination overhead.
  - "Role-play" agents (CEO, PM, QA personas) that are one model talking to itself with no new information or tools.

### 2.6 Self-improving / learning agents
- **Genuine learning mechanisms:** Each one needs an external signal and a persistent artifact that changes.
  1. **Memory write-back that is later read.** Example: progress files and git history ([Anthropic](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)), memory tool directories.
  2. **Eval-driven updates to prompts, skills or tools.** A failure is found in traces, a test is added, the prompt/skill/tool is changed, and the eval is re-run ([Anthropic evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)).
  3. **Automated prompt optimisation.** DSPy MIPRO, or GEPA's reflective Pareto search. GEPA beat GRPO by about 6 points on average (up to 19) with up to 35x fewer rollouts [evidence: [GEPA](https://arxiv.org/abs/2507.19457)].
  4. **Reflection with an external grounding signal** (test results, environment reward). Reflexion gained +22% on AlfWorld [evidence: [Reflexion](https://arxiv.org/abs/2303.11366)].
  5. **Fine-tuning or RL on the agent's own trajectories.** Real, but rarely done by individuals.
- **What only looks like learning:**
  - "Lessons learned" files nobody reads back.
  - Self-critique with no external check. Intrinsic self-correction often fails or degrades results, and error detection is the bottleneck [evidence, contested: see [Reflexion limits summary](https://arxiv.org/pdf/2303.11366) and Huang et al. 2023].
  - Personas that "remember" because a human edited a file.
  - Changelogs with no before/after metric.

---

## 3. Real agent system vs prompt theatre: checklist

Each criterion lists what to inspect, then pass/fail evidence.

1. **Something executes.**
   - Look for: entry point code (SDK script, harness config, CLI invocation) that runs a model with tools.
   - PASS: A runnable command and logs from a real run.
   - FAIL: Only .md files, with a human copy-pasting prompts.
2. **Tools are real.**
   - Look for: tool definitions backed by code or MCP servers.
   - PASS: Tool-call records with arguments and results in transcripts.
   - FAIL: Tools exist only as prose ("you can search the web").
3. **The loop has stopping criteria.**
   - Look for: max turns, budget, a verification condition.
   - PASS: A config or code limit, plus runs that ended on "verified done."
   - FAIL: An unbounded loop, or a "done" the agent declares itself with no check.
4. **An eval set exists.**
   - Look for: golden tasks with expected outcomes.
   - PASS: A versioned task file and a script that runs it.
   - FAIL: "Quality guidelines" inside prompts.
5. **Eval results are recorded over time.**
   - Look for: dated result files or a dashboard.
   - PASS: At least two runs compared before and after a change.
   - FAIL: No numbers, or one-off anecdotes.
6. **The feedback loop changed behaviour.**
   - Look for: a commit or diff to a prompt, skill or tool linked to a failure found in traces or evals.
   - PASS: Failure, change, then a measured improvement.
   - FAIL: Edits driven by taste, with no linked evidence.
7. **Memory is written by runs and read by runs.**
   - Look for: memory entries with run timestamps or IDs, and retrieval calls in later transcripts.
   - PASS: A run's behaviour demonstrably depends on a stored item.
   - FAIL: Memory files only humans edit, or a write-only log.
8. **Memory has a curation/forgetting policy.**
   - Look for: dedup or consolidation jobs, TTLs, conflict rules.
   - PASS: A policy exists and has been executed (entries pruned or merged).
   - FAIL: Append-only and ever-growing.
9. **The context budget is measured.**
   - Look for: per-turn token counts, sizes of always-loaded files, use of compaction or clearing.
   - PASS: Known token footprint, with instruction files kept small or ablated.
   - FAIL: Large always-on persona/rule files of unknown effect (risk per [arXiv 2602.11988](https://arxiv.org/abs/2602.11988)).
10. **Progressive disclosure is real.**
    - Look for: skills or docs loaded on demand.
    - PASS: Skill metadata is small, and transcripts show bodies loaded only when relevant.
    - FAIL: Everything concatenated into the system prompt.
11. **Guardrails are enforced in code.**
    - Look for: hooks, permission rules, sandbox, egress limits.
    - PASS: A blocked-action log, or a test showing a deny.
    - FAIL: "NEVER do X" only in prompt text.
12. **There is a human-in-the-loop gate for irreversible actions.**
    - Look for: interrupt or approval points.
    - PASS: Run logs show a pause and a resume with human input.
    - FAIL: No gate, or a gate that exists only as an instruction.
13. **Observability exists.**
    - Look for: traces of model and tool calls, cost, latency.
    - PASS: You can open any past run and replay or inspect it.
    - FAIL: No transcripts kept.
14. **Multi-agent structure is justified.**
    - Look for: a reason (parallel breadth, context isolation) and a cost comparison with a single agent.
    - PASS: Subagents have distinct tools or context and return compressed results, with token cost known.
    - FAIL: Persona roles (CEO/PM/QA) that share one model and the same information, with no measured gain.
15. **Model and harness changes are regression-tested.**
    - Look for: re-running evals after a model or harness version change.
    - PASS: Recorded comparisons across versions.
    - FAIL: Silent upgrades.

**Quick verdict rule:** If items 1, 2, 4 and 6 all fail, the system is prompt theatre, whatever the folder structure looks like.

---

## Sources

- Anthropic, Building effective agents: https://www.anthropic.com/engineering/building-effective-agents
- Anthropic, Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic, Multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Anthropic, Writing tools for agents: https://www.anthropic.com/engineering/writing-tools-for-agents
- Anthropic, Agent Skills: https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills ; open standard https://agentskills.io/
- Anthropic, Code execution with MCP: https://www.anthropic.com/engineering/code-execution-with-mcp
- Anthropic, Context management (memory tool, context editing): https://www.anthropic.com/news/context-management ; memory tool docs https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- Anthropic, Effective harnesses for long-running agents: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Anthropic, Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Anthropic, Infrastructure noise: https://www.anthropic.com/engineering/infrastructure-noise
- Claude Code hooks reference: https://code.claude.com/docs/en/hooks
- OpenAI, Harness engineering: https://openai.com/index/harness-engineering/ ; InfoQ coverage https://www.infoq.com/news/2026/02/openai-harness-engineering-codex
- Cognition, Don't build multi-agents: https://cognition.ai/blog/dont-build-multi-agents ; Multi-agents: what's actually working: https://cognition.ai/blog/multi-agents-working
- HumanLayer, 12-factor agents: https://www.humanlayer.com/blog/12-factor-agents
- Simon Willison, Agents definition: https://simonwillison.net/2025/Sep/18/agents/ ; Lethal trifecta: https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- Martin Fowler site, Agentic AI and security: https://martinfowler.com/articles/agentic-ai-security.html
- Chroma, Context rot: https://trychroma.com/research/context-rot
- Gloaguen et al., Evaluating AGENTS.md (2026): https://arxiv.org/abs/2602.11988
- Scaffold-effect position paper (preprint, not fully verified): https://arxiv.org/html/2605.23950
- LangGraph durable execution / interrupts: https://docs.langchain.com/oss/python/langgraph/durable-execution ; https://docs.langchain.com/oss/python/langgraph/interrupts
- Temporal on LangGraph durability (vendor): https://temporal.io/blog/temporal-langgraph-plugin-durable-execution
- Letta, Benchmarking agent memory: https://www.letta.com/blog/benchmarking-ai-agent-memory ; contested memory results: https://arxiv.org/html/2603.04814
- GEPA (ICLR 2026): https://arxiv.org/abs/2507.19457
- Reflexion: https://arxiv.org/abs/2303.11366
- Hamel Husain, Evals FAQ: https://hamel.dev/blog/posts/evals-faq/
- Splunk, LLM judge vs human eval (secondary): https://www.splunk.com/en_us/blog/learn/llm-judge-vs-human-evaluation.html
