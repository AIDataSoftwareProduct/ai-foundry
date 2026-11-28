# T1: Personal agentic setups and the "factory" pattern (as of Nov 2026)

Tags used: **[evidence]** = peer-reviewed or controlled measurement; **[practitioner report]** = first-hand account, not controlled; **[opinion/vendor]** = vendor claim, manifesto or commentary. A number is only as good as its source, and vendor numbers come from their own tests.

## TL;DR

- **Plain files beat clever infrastructure at personal scale.** For a single person (roughly 100 sources and a few hundred pages), the strongest pattern is Karpathy's "LLM wiki": immutable raw sources, a wiki the agent maintains, and a short schema file, navigated with `index.md`, `log.md` and grep. Coding agents went the same way, dropping vector indexes for agentic grep/glob/read. [practitioner report]
- **Instruction files help only when kept minimal.** The one controlled study of AGENTS.md-style files found that human-written files give at best small gains, LLM-generated ones slightly hurt, and both raise inference cost by more than 20%. Keep the always-loaded context short and move detail into skills that load on demand. [evidence]
- **Graphs pay off for multi-hop, global and temporal questions, not for lookup.** On single-fact retrieval, GraphRAG ties or loses to vector RAG, and full GraphRAG indexing costs about 1,000 times more (LazyGraphRAG closes that gap). "Context graph" is mostly a Dec-2025 VC/enterprise term for stored *decision traces*, not a personal-knowledge technique. [evidence + opinion/vendor]
- **Every "factory" uses the same blueprint:** fixed spec as input, stations with fresh context, state kept on disk and in git, automated verification as the gate, evals for the factory itself, and humans placed at spec and acceptance rather than at every step. The tests do the gating. Agent self-review is not a gate. [practitioner report]
- **Treat productivity claims with caution.** The best RCT (METR, early-2025 tools) found experienced developers 19% *slower* while believing they were 20% faster. Multi-agent research uses about 15 times the tokens of chat. Fully "dark" factories run up comprehension debt. [evidence]

---

## 1. Personal agentic setups ("second brain for agents")

**Karpathy's LLM wiki (Apr 2026).** The gist describes three layers ([gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)):
- **raw sources:** immutable; the agent reads them but never edits them
- **the wiki:** markdown summaries plus entity, concept and synthesis pages, all owned by the LLM
- **a schema file** (CLAUDE.md or AGENTS.md): sets conventions and workflows, and the human and LLM co-evolve it

It defines three operations:
- **Ingest:** one source "might touch 10-15 wiki pages"
- **Query:** answers can be filed back into the wiki, so explorations compound
- **Lint:** checks for contradictions, stale claims, orphan pages and missing links

`index.md` is a one-line-per-page catalogue that the agent reads first. `log.md` is append-only, with greppable prefixes such as `## [date] ingest | Title`. Karpathy says the index approach works "surprisingly well at moderate scale (~100 sources, ~hundreds of pages)". Beyond that he suggests local hybrid search (qmd: BM25 + vector + reranker) rather than a full RAG stack. The gist gives no benchmarks. [practitioner report] Many template repos copy the `raw/ wiki/ CLAUDE.md` layout and use Obsidian as the viewer ([example](https://github.com/balukosuri/llm-wiki-karpathy)). [practitioner report]

**PARA-for-agents.** Community vaults use Forte's Projects/Areas/Resources/Archive folders, with a root CLAUDE.md that explains the layout and an `Agents/` folder for agent configs. Claudesidian is one such starter kit ([README](https://cdn.jsdelivr.net/gh/heyitsnoah/claudesidian@main/README.md), [AI Maker](https://aimaker.substack.com/p/para-method-tiago-forte-claude-code-obsidian-ai-productivity-os)). I found no primary Forte source on agent-specific PARA. PARA works as a human navigation scheme. The agent gains from it mainly because paths become predictable and "Projects" marks what is currently active. [opinion]

**AGENTS.md / CLAUDE.md.** AGENTS.md is plain markdown with no schema. The agent reads the nearest file up the directory tree, and an explicit user prompt overrides it. OpenAI released it in Aug 2025, and it was donated to the Linux Foundation's Agentic AI Foundation in Dec 2025 ([InfoQ](https://infoq.com/news/2025/08/agents-md/)). Claude Code reads CLAUDE.md, so a common trick is a CLAUDE.md that imports AGENTS.md. **The key evidence:** Gloaguen et al. tested context files on SWE-bench and on AGENTbench, a new benchmark built from repos with real developer-written files ([arXiv 2602.11988](https://arxiv.org/abs/2602.11988)):
- LLM-generated files slightly *reduced* success rates.
- Developer-written files gave only small gains.
- Both types raised cost by more than 20%, because agents explored and tested more.

The authors recommend that files "describe only minimal requirements". [evidence]

**Skills and memory.** A skill is a folder containing SKILL.md. Only its name and description (about 100 tokens) load at startup, and the body loads when triggered ("progressive disclosure") ([Anthropic engineering](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), [Claude Code docs](https://code.claude.com/docs/en/skills.md)). Memory files cost context in every session, so the guidance is to keep standing instructions concise and move reference material into skills. [vendor docs, consistent with the evidence above]

**Long-running work.** Anthropic's harness post uses an "initializer" session that creates three things ([Anthropic](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents)):
- an `init.sh`
- a `claude-progress.txt` log
- a feature list and an initial git commit

Each later session reads the git log and progress file, runs a smoke test, does one feature, and leaves the repo clean. This is the same idea as Karpathy's index and log: **state on disk, fresh context each session**. [practitioner report from the vendor]

**What works and what rots.**
- **Works:** append-only logs, a curated index, immutable raw/, git history, small schema files, and skills that load on demand.
- **Rots:**
  - auto-generated CLAUDE.md "encyclopedias"
  - memory files that pile up stale facts
  - summaries with no link back to their source
  - folder taxonomies nobody maintains
  - vector indexes that drift out of date as files change (the freshness point in the Claude Code discussion below)

Karpathy's lint step exists precisely because wikis rot without it.

## 2. Context graphs and knowledge graphs for RAG

**What each system is:**
- **GraphRAG (Microsoft):** an LLM extracts entities and relations, then builds community summaries. Good for "global" sense-making questions, expensive to index.
- **LazyGraphRAG:** builds the index with NLP instead of an LLM. Microsoft says indexing costs the same as vector RAG and 0.1% of full GraphRAG, with comparable global-query quality at more than 700 times lower query cost ([MSR blog](https://www.microsoft.com/en-us/research/blog/lazygraphrag/)). [vendor research]
- **HippoRAG 2:** retrieval with Personalized PageRank. The authors report about 78 F1 averaged over five QA sets, against about 73 for a strong dense retriever (NV-Embed-v2) and about 65 for GraphRAG/RAPTOR, at lower indexing cost ([arXiv 2502.14802](https://arxiv.org/abs/2502.14802)). [evidence, author-run]
- **LightRAG:** a cheaper graph plus vector hybrid. I found no clean head-to-head comparison.

**When graphs win.** Controlled comparisons agree on the pattern:
- On simple fact retrieval, text chunks and graphs roughly tie (about 60.9 vs 60.1).
- Graphs win on complex reasoning (about 53 vs 43) and summarisation (about 64 vs 51) (GraphRAG-Bench, [arXiv 2506.05690](https://arxiv.org/abs/2506.05690)). The same paper notes that GraphRAG "frequently underperforms vanilla RAG" on real tasks.
- Han et al. found no universal winner: RAG is better for single-hop, graphs for multi-hop ([arXiv 2502.11371](https://arxiv.org/abs/2502.11371)).
- "UnWeaving the knots of GraphRAG" finds the advantage reverses on some datasets and argues "VectorRAG is almost enough" ([arXiv 2603.29875](https://arxiv.org/abs/2603.29875)).

[evidence] Bottom line: **test on your own questions.** Graphs earn their cost when questions span many documents ("how do X, Y, Z relate across 200 notes?"), involve time ("what was true in March?"), or need corpus-wide themes.

**Graph memory for agents:**
- **Zep/Graphiti:** a temporal KG that records how long each fact was valid. It scores 94.8% vs 93.4% for MemGPT on DMR, and reports up to +18.5% accuracy and -90% latency on LongMemEval ([arXiv 2501.13956](https://arxiv.org/abs/2501.13956)). [vendor paper]
- **mem0:** its graph variant (Mem0g) scores only about 2% above plain mem0 on LOCOMO ([arXiv 2504.19413](https://arxiv.org/abs/2504.19413)). [vendor paper]
- **Independent check:** an independent comparison found mem0 more efficient than Graphiti, with accuracy differences that were not significant ([arXiv 2601.07978](https://arxiv.org/abs/2601.07978)). [evidence]

The vendors' benchmarks disagree with each other. Full-context or file-based baselines often stay competitive.

**Plain files + grep (agentic search).** Boris Cherny (Claude Code) has said early Claude Code used Voyage embeddings, and agentic search with grep/glob/read "generally works better": the results are exact, the files are always fresh, and nothing has to be kept in sync ([summary of Latent Space interview](https://smartscope.blog/en/ai-development/practices/rag-debate-agentic-search-code-exploration/)). [practitioner report, secondary source] This works best on text a model can name its way into (code, well-titled notes). It works worse on large prose corpora with synonyms. That is where hybrid BM25 + vector search (e.g. qmd) is the next step, before graphs.

**"Context graph" as a term.** The term comes from Foundation Capital's Dec-2025 essay "AI's trillion-dollar opportunity: Context graphs" (Gupta & Garg) ([FC follow-up](https://foundationcapital.com/context-graphs-one-month-in/)). It means a queryable record of *decision traces*: what context an agent used, which policy and exception applied, who approved, and what precedent applied. The essay frames this as the next system of record. Neo4j, Arize and others have adopted the term ([Neo4j](https://neo4j.com/blog/agentic-ai/context-graph-ai-agent-memory/), [Arize](https://arize.com/blog/how-context-graphs-turn-agent-traces-into-durable-business-assets/)). Forrester calls it "a convergence, not an invention" and notes that "persistence is never the hard part — fidelity is" ([Forrester](https://www.forrester.com/blogs/context-graphs-are-a-convergence-not-an-invention/)). [opinion/vendor] **Personal translation:** a `decisions/` log of ADR-style notes with links already captures 80% of this.

**Costs.**
- Full GraphRAG: LLM calls for every chunk at index time, with re-indexing on change.
- Graph memory: a graph database to run, plus extraction errors that compound.
- Files: close to zero.

## 3. Factories

**Software factory.** The term covers several versions:
- **Factory.ai "Droids":** pitched as an agent-native SDLC (plan, build, review, ship). The company claims 58.75% on Terminal-Bench (Sep 2025), attributed to agent design over model choice ([Factory](https://factory.ai/news/terminal-bench)). [vendor]
- **StrongDM's "Software Factory" (Feb 2026):** humans write specs and curate scenarios; agents write, test and ship with *no human code review*. Validation runs against a "Digital Twin Universe" of mocked SaaS dependencies: "validation replaces code review". The manifesto suggests spending at least $1,000 per engineer per day on tokens ([StrongDM](https://www.strongdm.com/blog/the-strongdm-software-factory-building-software-with-ai), [Willison](https://simonwillison.net/2026/Feb/7/software-factory/)). [vendor/practitioner]
- **Critiques:** "trusted by whom?" ([Stanford CodeX](https://law.stanford.edu/2026/02/08/built-by-agents-tested-by-agents-trusted-by-whom/)), and the point that a dark factory takes on comprehension debt as fast as it can, with the tests green the whole time ([Osmani](https://addyosmani.com/blog/software-factories/)). [opinion]
- **"Ralph loop" (Huntley):** a bash loop that re-runs an agent with a fresh context against pinned specs and a plan file until the code converges. Thoughtworks put it on its Radar ([Thoughtworks](https://www.thoughtworks.com/en-us/radar/techniques/ralph-loop)), and Anthropic shipped a Stop-hook plugin version. [practitioner report]
- **Reality check:** METR's RCT found a 19% slowdown for experts on mature repos with early-2025 tools ([METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)). [evidence; tools have improved since]

**Data factory.** Analytics and data-engineering agents:
- **Benchmarks:** Spider 2.0 launched with agents at about 21% (o1-preview) and dbt-project tasks at 12.8% ([arXiv 2411.07763](https://arxiv.org/abs/2411.07763)). Later leaderboard entries on subsets claim more than 90%, but answers are public for part of the set. [evidence + caveat]
- **Context layer as the lever:** context drives accuracy more than the model does. One evaluation went 0% → 50% (modelled dbt tables) → 78.9% (descriptions and metrics) with the same model ([dbt/Data Culture](https://www.getdbt.com/blog/data-culture-ai-analytics-agent-trust-context)). dbt reports 98% via a semantic layer vs 90% with raw SQL ([dbt](https://www.getdbt.com/blog/semantic-layer-ai-analyst-accuracy)). [vendor]
- **Lesson:** in a data factory, the semantic layer plus golden-question evals is the quality gate.

**Research factory.** Anthropic's multi-agent research system has a lead agent plan and spawn parallel subagents, plus a citation agent. Results ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)):
- 90.2% better than a single Opus 4 agent on an internal eval
- about 15 times the tokens of chat
- token usage explains 80% of the variance in performance

Anthropic says it is worth it only for high-value, parallelisable tasks. [vendor, with candid cost data]

**Knowledge factory.** Continuous ingest → synthesise → maintain. Karpathy's ingest/query/lint loop is the minimal version. Context graphs are the enterprise version.

**Common blueprint.**

| Element | Software | Data | Research | Knowledge |
|---|---|---|---|---|
| Input (pinned) | spec + scenarios | question + semantic layer | research brief | raw source |
| Stations | plan → implement → test → review | plan → SQL/dbt → validate | plan → parallel search → synthesise → cite | ingest → summarise → link → index |
| Gate | tests/scenarios pass | golden-question evals, reconciliation | citation check, source coverage | lint (contradictions, orphans, uncited claims) |
| State | git, progress file, feature list | dbt repo, metric defs | memory/plan file | wiki, index.md, log.md |
| Human checkpoint | spec + merge/acceptance | metric definitions, sign-off | brief + final read | schema + spot-review |
| Factory eval | SWE/Terminal-Bench, internal scenarios | Spider/BEAVER, golden sets | internal LLM-judge rubric | periodic Q&A test set |

Five invariants hold across all four ([Anthropic harness](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents), [Huntley via Thoughtworks](https://www.thoughtworks.com/en-us/radar/techniques/ralph-loop)):
1. Fixed, human-owned inputs.
2. Fresh context for each station, with state kept on disk.
3. Deterministic gates where possible: tests, schemas, link checkers.
4. An eval set for the factory itself.
5. Failure triage fed back into specs, schema or skills, not just retries.

## 4. A good personal knowledge factory (Windows laptop, one person)

**Layout** (a single git repo, PARA on top):
```
Knowledge-Factory/
  AGENTS.md           # <=60 lines: layout, rules, workflows; CLAUDE.md = "@AGENTS.md"
  0-Inbox/            # capture; anything goes
  1-Projects/ 2-Areas/ 3-Resources/ 4-Archive/
  raw/                # immutable sources (clipped md, PDFs), never edited by agents
  wiki/               # agent-owned pages; each claim links to raw/ or URL
  index.md            # one line per wiki page; agent reads first
  log.md              # append-only: "## [YYYY-MM-DD] ingest|query|lint | title"
  decisions/          # ADR-style notes = personal "context graph"
  .claude/skills/     # ingest/, lint/, research/, weekly-review/ (SKILL.md each)
  evals/questions.md  # 20-30 questions with known answers + source paths
```

**Loop:**
- **Ingest skill:** move the item from the inbox to `raw/`, update or create wiki pages, update the index, append to the log, commit.
- **Query:** grep and the index first, and file good answers back into the wiki.
- **Weekly lint skill:** contradictions, orphans, stale claims, uncited lines, index drift.
- **Monthly:** run `evals/questions.md` and record the score in the log.

Use git commits as the undo button and audit trail: one commit per ingest.

**Gates and humans:**
- The human owns AGENTS.md, the skill definitions and `decisions/`.
- Agents may write only to `wiki/`, `index.md` and `log.md` without asking.
- Review the git diff on ingests that touch more than about 10 pages.

**Scale-up path, only when needed:**
1. Grep and the index.
2. Add local hybrid search (qmd or a small BM25 + embedding script using `nomic-embed-text` via Ollama) once pages run past a few hundred or synonyms start to hurt.
3. Add a graph (LightRAG / LazyGraphRAG-style) only if the eval set shows multi-hop failures that search can't fix.

**Local models (Ollama):**
- **Use them for:** cheap or private bulk jobs such as embeddings, first-pass summaries of sensitive files, and tagging.
- **Keep with frontier agents (Claude Code/Codex):** synthesis and lint.

**Windows notes:** use Git Bash or WSL for the shell scripts, keep paths short and free of spaces, and set `core.autocrlf` consistently.

## Patterns that work

- Immutable raw sources with an agent-owned derived layer, and every claim linked to its source. [practitioner report]
- `index.md` + `log.md` with greppable prefixes, and state on disk instead of in the chat. [practitioner report]
- Minimal, human-written instruction files, with depth moved into skills that load on demand. [evidence: arXiv 2602.11988]
- Fresh context for each task or station (Ralph loop, harness initializer). [practitioner report]
- Deterministic gates (tests, scenarios, golden questions) and a small eval set for the system itself. [practitioner report + vendor data]
- A semantic or context layer for data agents, which matters more than model choice. [vendor, consistent across sources]
- Escalating retrieval: grep → hybrid search → graph, each step justified by eval failures. [evidence: GraphRAG benchmarks]

## Anti-patterns that rot

- LLM-generated mega CLAUDE.md/AGENTS.md files: cost goes up, success goes down. [evidence]
- Ever-growing memory files with no expiry or lint. [opinion]
- A full GraphRAG/KG stack for a personal corpus without measuring single-hop vs multi-hop needs. [evidence on cost and quality]
- Vector indexes that drift out of sync with live files. [practitioner report]
- Elaborate folder taxonomies the agent must guess at. Predictable paths and the index beat depth. [opinion]
- "Dark" pipelines with agent-only review and no scenario tests: comprehension debt piles up while the tests stay green. [opinion]
- Multi-agent fan-out on low-value tasks, at about 15 times the tokens. [vendor data]
- Trusting self-reported speedups: METR found a 39-point gap between perceived and measured speed. [evidence]

## Sources

- Karpathy, LLM Wiki gist: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
- LLM wiki template: https://github.com/balukosuri/llm-wiki-karpathy
- Claudesidian README: https://cdn.jsdelivr.net/gh/heyitsnoah/claudesidian@main/README.md
- PARA + Claude Code: https://aimaker.substack.com/p/para-method-tiago-forte-claude-code-obsidian-ai-productivity-os
- AGENTS.md (InfoQ): https://infoq.com/news/2025/08/agents-md/
- Gloaguen et al., Evaluating AGENTS.md: https://arxiv.org/abs/2602.11988
- Anthropic, Agent Skills: https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- Claude Code skills docs: https://code.claude.com/docs/en/skills.md
- Anthropic, Effective harnesses for long-running agents: https://anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Anthropic, Multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Agentic search vs RAG in Claude Code (secondary): https://smartscope.blog/en/ai-development/practices/rag-debate-agentic-search-code-exploration/
- Microsoft LazyGraphRAG: https://www.microsoft.com/en-us/research/blog/lazygraphrag/
- GraphRAG-Bench: https://arxiv.org/abs/2506.05690
- RAG vs GraphRAG (Han et al.): https://arxiv.org/abs/2502.11371
- UnWeaving GraphRAG: https://arxiv.org/abs/2603.29875
- HippoRAG 2: https://arxiv.org/abs/2502.14802
- Zep/Graphiti: https://arxiv.org/abs/2501.13956
- Mem0: https://arxiv.org/abs/2504.19413
- mem0 vs Graphiti independent: https://arxiv.org/abs/2601.07978
- Foundation Capital, context graphs follow-up: https://foundationcapital.com/context-graphs-one-month-in/
- Forrester on context graphs: https://www.forrester.com/blogs/context-graphs-are-a-convergence-not-an-invention/
- Neo4j context graph: https://neo4j.com/blog/agentic-ai/context-graph-ai-agent-memory/
- Arize context graphs: https://arize.com/blog/how-context-graphs-turn-agent-traces-into-durable-business-assets/
- Factory.ai Terminal-Bench: https://factory.ai/news/terminal-bench
- StrongDM Software Factory: https://www.strongdm.com/blog/the-strongdm-software-factory-building-software-with-ai
- Willison on software factory: https://simonwillison.net/2026/Feb/7/software-factory/
- Stanford CodeX critique: https://law.stanford.edu/2026/02/08/built-by-agents-tested-by-agents-trusted-by-whom/
- Osmani, Software factories light and dark: https://addyosmani.com/blog/software-factories/
- Thoughtworks Radar, Ralph loop: https://www.thoughtworks.com/en-us/radar/techniques/ralph-loop
- METR RCT: https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
- Spider 2.0: https://arxiv.org/abs/2411.07763
- dbt / Data Culture analytics agent: https://www.getdbt.com/blog/data-culture-ai-analytics-agent-trust-context
- dbt semantic layer accuracy: https://www.getdbt.com/blog/semantic-layer-ai-analyst-accuracy
