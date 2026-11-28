# Personal AI Knowledge Operating System: Prior Art, Theory, and 2026 Tooling

## TL;DR
- **Build the system, but build it small and steal liberally.** The graveyard of PKM tools (Xanadu, Cyc, Roam, Mem, Rewind) teaches three lessons: rigidity kills, maintenance is the unsolved problem, and the moment a tool requires more discipline than it returns insight, users abandon it. Your Kuzu/LanceDB/SQLite/RDFLib/LangGraph stack is technically sound but **Kuzu was acquired by Apple and archived on October 10, 2025** — this is the single biggest risk in your plan and forces an immediate decision.
- **The contrarian view (Karpathy's "LLM Wiki" gist, April 2026, 5,000 stars and 4,282 forks within days, 17 million views) is real and worth taking seriously**: at personal scale (~100 sources, hundreds of pages), a git repo of markdown files curated by an LLM agent outperforms a full KG+vector+ontology stack — because the *bookkeeping* is the bottleneck, not retrieval. Your design should beat this baseline or borrow from it.
- **The theory is settled, the tooling is good enough, the unsolved problem is ontology evolution.** Industry surveys consistently find that fewer than 15% of enterprises have moved knowledge-graph projects beyond pilot stage (improvado.io Enterprise Knowledge Graph guide, 2026), and the dominant failure mode is "ontology drift" — schemas going stale while data moves on. A *self-improving* ontology is the genuine research bet in your design; everything else is integration.

## Key Findings

### Part 1 — Prior Art: what works, what died, and why

1. **The vision is 80 years old and unbuilt.** Bush's Memex (1945) → Engelbart's NLS (1968) → Nelson's Xanadu (announced 1960, partial release 2014) → Lenat's Cyc (1984–present). Every generation has rebuilt the same dream. Xanadu failed because it was ambitious in the wrong dimension (transclusion, micropayments, two-way links across the public web) before basic plumbing existed. Cyc taught the inverse lesson: 1,000+ person-years of hand-coded common sense produced something brittle and largely commercially irrelevant — Lenat's "no free lunch" admission is the canonical warning against top-down ontology projects. Per his own 2005 retrospective ("CYC: Lessons Learned in Large-Scale Ontological Engineering"), suboptimal ontology choices just mean the KB has to be bigger and more verbose to compensate — and by 1995 Cyc had ingested 100K concepts and 1M assertions at a cost of 100 person-years.

2. **The PKM graveyard since 2020:** Roam Research went from cult to ~1M monthly visits and falling (peak 2020–21 to clear decline by 2024–25), killed by closed ecosystem, slow product velocity, cloud lock-in, $15/mo pricing, and the *misalignment between linking effort and insight return*. Dan Shipper, in *Every*'s "The Fall of Roam," wrote: "we got a garbage dump full of crufty links and pieces of text we hardly ever revisit. And we feel guilty and sad about it." Mem.ai pivoted heavily and survives as an AI-folderless notes tool. **Rewind.ai → Limitless → acquired by Meta in December 2025**; Rewind Mac app shut down Dec 19, 2025; EU/UK service terminated; existing Pendant users get one year of support then obsolescence. The lesson is brutal: "always-on capture" is structurally incompatible with consumer trust and privacy law (GDPR effectively blocked the EU rollout).

3. **The survivors are local-first and dumb.** Obsidian (markdown vault, plugins, ~5M monthly visits), Logseq (open-source outliner), and TheBrain (since 1998, 3D graph) endure because they own none of your data and impose no schema. Obsidian + Karpathy's LLM-Wiki pattern is now the dominant 2026 baseline for technical users.

4. **Industrial KGs ≠ personal KGs.** Google's Knowledge Graph, Wolfram Alpha, and Apple's on-device graph (the real motive for Apple acquiring Kuzu in October 2025 — per Tanmay Deshpande's deep dive on Medium, Kuzu's factorized execution, worst-case optimal joins, and Umbra-style storage engine were designed for exactly the on-device "reasoning about relationships across your entire digital life, on-device, without a server" use case Apple Intelligence needs) operate at scales irrelevant to one human. They teach two transferable patterns: **schema.org as the lingua franca for entity types**, and **entity resolution as the hardest problem** (not retrieval).

5. **2024–26 academic state of the art.** The PersonalAI paper (Menschikov et al., arXiv:2506.17001, Skoltech, last revised April 2026) is the closest match to your design: an LLM-built-and-updated KG with hybrid edges + hyperedges, multiple retrieval algorithms (A*, beam, WaterCircles), Redis+MongoDB cache, Ollama-served 7B/8B local LLMs, single NVIDIA TITAN RTX 24GB GPU. Their finding: structured KG beats vanilla GraphRAG on multi-hop QA but only when retrieval is *plural* (several traversal algorithms running in parallel and reranked). HippoRAG2, AriGraph, and LightRAG are the relevant baselines. **GraphRAG is not always a win**: Han et al. 2025 showed Microsoft GraphRAG underperforms vanilla RAG by 13.4% on Natural Questions, with a 16.6% drop on time-sensitive queries.

6. **The current open-source second-brain ecosystem:**
   - **khoj-ai/khoj** (34.1k stars, 2.1k forks per GitHub, May 2026) — self-hostable AI second brain, supports Ollama, Obsidian plugin, MCP server, semantic search across PDFs/markdown/Notion. Closest production-ready precedent.
   - **flepied/second-brain-agent** — MCP-server-based retrieval over notes.
   - **decodingml/second-brain-ai-assistant-course** — full open-source course building exactly this kind of system with LLMOps practices.
   - **eugeniughelbur/obsidian-second-brain** — Karpathy-LLM-Wiki-pattern implementation over Obsidian with scheduled agents and "auto-synthesis."
   - **NousResearch/hermes-agent** — model-agnostic agent that maintains an LLM Wiki via git.

7. **Karpathy's LLM Wiki (gist 442a6bf555914893e9891c11519de94f, created April 4, 2026; "Within days it had 17 million views, 5,000 stars, and 4,282 forks," per Sathish Raju's Medium analysis).** Three-layer architecture: `raw/` ("immutable — the LLM reads from them but never modifies them. This is your source of truth"), `wiki/` ("a directory of LLM-generated markdown files… The LLM owns this layer entirely"), `CLAUDE.md`/`AGENTS.md` ("the key configuration file — it's what makes the LLM a disciplined wiki maintainer rather than a generic chatbot"). Three operations: ingest, query, lint. Karpathy explicitly: *"This works surprisingly well at moderate scale (~100 sources, ~hundreds of pages) and avoids the need for embedding-based RAG infrastructure."* His search recommendation at scale is `qmd` — a local BM25 + vector hybrid over markdown, *not* a graph DB. The clearest contrarian voice (X user @SpaceWelder314, quoted by VentureBeat): *"No vector database. No embeddings... Just markdown, FTS5, and grep… Every bug fix… gets indexed. The knowledge compounds."* Honest critique from @a-a-k in the gist comments (May 2, 2026): *"This is a nice personal workflow, but the hype is way ahead of the evidence… An LLM Wiki is lossy compression. You take raw documents and rewrite them into derived wiki pages… Once people start querying the wiki instead of the original material, summary errors become part of the knowledge base."*

### Part 2 — Theory: the foundations that matter

**Cognitive science.** Spreading activation theory (Collins & Loftus, 1975) is the mechanistic justification for graph storage: human semantic memory retrieves by activating neighboring concepts, not by keyword match. Tulving's distinction between episodic and semantic memory maps onto your design: episodic = log of inputs with timestamps, semantic = the consolidated ontology. Sweller's cognitive load theory bounds how much explicit structure a user can maintain — empirically, fewer than ~7 top-level categories before friction dominates. This is why Roam's anything-links-anything model felt liberating then exhausting: it traded structure for unbounded cognitive load.

**Knowledge representation.** Minsky's frames-and-slots (1974) is essentially the property-graph model — and is the right primitive for a personal system because attributes are first-class. RDF triples are theoretically purer but verbose; property graphs win for solo developer ergonomics. Schema.org's vocabulary types are the most pragmatic "upper ontology" to seed from (BFO, DOLCE, SUMO are philosophically rigorous but unusable solo).

**DIKW pyramid.** Data → Information → Knowledge → Wisdom is the right framing for your tiers: SQLite holds data + system metadata; LanceDB indexes information (chunks); Kuzu/RDF holds knowledge (typed relations); the LLM orchestrator produces wisdom (synthesis). Be skeptical of the pyramid being too clean — recent critiques (Rowley, 2007; Frické, 2009) point out wisdom is not just "more abstracted knowledge."

**Ontology theory.** The Open World Assumption (OWA) is critical for self-updating systems: *absence of a fact ≠ falsity*. OWL is OWA-native; SQL/property-graph defaults are Closed World, which silently invalidates inference. For a self-improving system you want OWA semantics on top of property graph storage — exactly what Owlready2 enables by running an OWL reasoner (HermiT or Pellet) over an SQLite-backed quadstore. Forward chaining = derive everything possible eagerly (good for batch consolidation); backward chaining = answer queries on demand (good for interactive use). The genuine failure mode of personal ontologies is **rigidity**: once committed, schemas resist evolution. The arXiv literature on ontology evolution (Kondylakis et al. 2011, Papavassiliou 2010, Pernisch et al. 2024 — "LOT4KG") gives concrete patterns: detect high-level changes against versioned RDF, rewrite SPARQL queries to bridge, maintain SHACL shapes for validation. Operational reality, per Alexander Shereshevsky's "Ontology Drift" analysis (Graph Praxis on Medium, February 2026): "Once deployed, the ontology enters a maintenance phase that is, in practice, no maintenance at all… The more isolated the ontology, the less visibility anyone has into its drift, and the less organizational pressure there is to maintain it."

**Knowledge graph theory.** RDF (subject-predicate-object) vs. property graphs (nodes+edges with attributes). For personal scale, **property graphs win** on developer ergonomics; RDF wins on inferenceability. Hybrid is feasible: store property graph in your graph DB, project to RDF via RDFLib for OWL reasoning passes. Entity resolution (when are two nodes the same?) is the single hardest problem and gets worse as the graph grows — LLM-based ER works (~98.8% precision when schema-guided per recent GraphRAG papers) but introduces hallucination risk. Personalized PageRank is the workhorse traversal algorithm (HippoRAG's core trick). Community detection (Louvain, Leiden) is what Microsoft GraphRAG uses for hierarchical summarization.

**Self-improving systems.** Reflexive systems (von Foerster's second-order cybernetics) model themselves. For your design, this means the schema is data in the graph, not code outside it — the system can query its own ontology and modify it. The stability–plasticity dilemma (Grossberg) is the deep tension: too plastic and old knowledge dissolves (catastrophic forgetting); too stable and the system can't adapt. Bayesian belief updating with explicit confidence on each assertion is the cleanest solution, but expensive. Active learning theory (Settles, 2009) says: have the system ask the human when uncertainty is high near a decision boundary. Autopoiesis (Maturana & Varela) is philosophically attractive but operationally vague — useful as design language, not as an implementation guide.

**Information retrieval.** Vector space model + BM25 hybrid beats either alone on every recent benchmark (TREC-DL, BEIR). Dense retrieval handles semantic paraphrase, BM25 handles rare terms and proper nouns. The "lost in the middle" problem (Liu et al., 2023) is real: LLMs attend most to context-window edges, so reranking and chunking strategies dominate retrieval quality far more than the choice of vector DB.

**Adjacent fields worth borrowing from:**
- **Library science** — Ranganathan's *faceted classification* (1933) is the better model than Dewey/UDC for a personal system: every item gets coordinates on multiple independent facets (time, project, person, type, source) rather than a single hierarchy. This is exactly what property-graph attributes give you for free.
- **Category theory** — overkill for storage but useful framing for schema migration: a schema change is a functor between graph categories. Ontology evolution literature (Pernisch et al.) implicitly uses this.
- **Semiotics** — Peirce's triadic sign (sign/object/interpretant) maps to (entity_id / referenced_thing / current LLM interpretation). Useful for representing uncertainty in entity reference.
- **Systems theory** — Beer's Viable System Model gives you the recursive structure: each subagent should embody the same operations (sense, decide, act, model) at its scale.

### Part 3 — Tools: 2026 landscape, opinionated

#### Graph databases (local embedded)
- **Kuzu** — *the biggest red flag in your plan*. **Archived October 10, 2025 after Apple acquisition; 3,884 stars and 470 forks at archive (per github.com/kuzudb org page). Last release v0.11.3. No new features, no security patches, no community support.** The PyPI page reads: "This project has been archived. The maintainers of this project have marked this project as archived. No new releases are expected." Two forks exist: **bighorn** (Kineviz) and **LadybugDB**, which calls itself "the only viable successor to Kuzu." Neither is battle-tested. *Recommendation: do not start a new project on Kuzu in mid-2026.* Either commit to maintaining the fork yourself, migrate to a successor, or pick a different DB.
- **NetworkX** — pure-Python, in-memory, perfect for prototyping the graph layer and running algorithms (PageRank, community detection). Will fall over above ~1M edges. Use as algorithm runtime, not primary storage.
- **Neo4j Desktop / Community** — production-proven but heavy (JVM, multi-GB resident); embedded mode awkward in Python. Cypher is the lingua franca and worth knowing. Overkill at personal scale.
- **Memgraph** — Cypher-compatible, faster than Neo4j on many traversals, but server-process (Docker), not embedded.
- **ArangoDB embedded** — multi-model (document + graph), but the embedded story is weak.
- **DuckDB with graph extensions** — pgduckdb / DuckPGQ extension implements SQL/PGQ. Promising but immature. DuckDB + vss extension also gives you vectors in the same process. Plausible *replacement for Kuzu* if you can express your queries in SQL/PGQ.
- **igraph** — C-core with Python bindings, fastest algorithms in pure-graph world. Pair with persistence layer.

**Opinionated pick post-Kuzu:** prototype on NetworkX, persist to DuckDB (with DuckPGQ + vss) or SQLite. This is heretical to your stated stack but materially safer. If you stay on Kuzu, pin the version and budget time to absorb the fork.

#### Vector databases (local embedded)
- **LanceDB** (~10,000 stars, 850 forks; current Python v0.31.0-beta.10, May 2026; Apache-2.0) — Lance columnar format, zero-copy, scales past memory cleanly, multimodal-friendly. Used by Midjourney in production. **Strong pick.** IVF_PQ index trades recall for memory (~88% recall@1 vs Qdrant's ~95% HNSW), which matters at scale but not at personal scale.
- **ChromaDB** — easiest API, 2025 Rust rewrite gave 4x speedup. The most common starter choice in 2026.
- **Qdrant local** — Rust, HNSW, best metadata-filtered search. Heavier than LanceDB; runs as separate process.
- **sqlite-vec** (Alex Garcia, Mozilla Builders project) — successor to sqlite-vss. **Pure C, no dependencies, runs everywhere SQLite runs, including WASM.** Ideal for keeping everything in one .db file. Still v0.x; index types limited.
- **DuckDB vss** — experimental HNSW extension; index must fit in RAM; checkpoint rewrites whole index. Fine at personal scale; awkward at production scale.
- **Faiss** — library not a database. Use only if you want to roll your own.

**Opinionated pick:** LanceDB for primary, sqlite-vec as fallback if you want a single-file deployment.

#### Ontology + OWL (Python)
- **Owlready2** (J-B Lamy, LIMICS) — the only practical option for a solo Python developer. Optimized RDF quadstore backed by SQLite, transparent Python class manipulation, built-in HermiT/Pellet reasoners, native SPARQL plus RDFLib bridge. Per the project page: "as a graph/object database, it beats Neo4J, MongoDB, SQLObject and SQLAlchemy in terms of performance" — author-run benchmarks, take with grain of salt, but the tool is genuinely fast.
- **RDFLib** — lower level, more flexible, slower. Use as the lingua franca between Owlready2 and any external RDF.
- **Apache Jena via py4j** — don't. Operational overhead not worth it for solo.
- **pyLODE** (RDFLib org) — useful for generating human-readable ontology documentation from your OWL files; helps when you re-read your own ontology six months later.

**Opinionated pick:** Owlready2 for storage + reasoning, RDFLib for interop, pyLODE for docs.

#### Local embedding models (Ollama, April 2026 state)
- **mxbai-embed-large** (335M params, 1024-dim, 512-token context) — 64.68 MTEB, 54.39 retrieval. Best retrieval score among lightweight models but 512-token cap is a real problem for long passages.
- **nomic-embed-text** (137M, 768-dim, 8192-token context) — 62.39 MTEB. Best speed/context tradeoff. Beats mxbai on short direct questions in head-to-head tests (63.75% vs 57.5% per Tiger Data benchmark).
- **bge-m3** (568M, multilingual, 8192 context) — 72% retrieval accuracy in TigerData benchmark, multilingual king, slightly degrades at 8K (0.92 needle-in-haystack). Best general-purpose pick if you have the VRAM.
- **snowflake-arctic-embed** — competitive on English short text; lighter than bge-m3.
- **qwen3-embedding** — newer (Alibaba), strong on multilingual.

**Opinionated pick:** **bge-m3** as primary; **nomic-embed-text** as fast fallback for long documents. mxbai only if you've chunked aggressively to ≤512 tokens.

The hard truth from 2026 benchmarks (Milvus blog, Cheney Zhang): lightweight local embedders (mxbai, nomic) collapse to 0.4–0.6 needle-in-haystack accuracy at 4K characters. For deep retrieval, you may need to either chunk aggressively, use a stronger embedder (Voyage / Gemini Embed 2 / Qwen3-VL-8B), or supplement with BM25.

#### LLM orchestration
- **LangGraph** (langchain-ai/langgraph) — **v1.0 GA October 22, 2025; current release v1.1.10 (May 2026 GitHub releases); MIT license.** LangChain's own changelog: "LangGraph 1.0 is the first stable major release in the durable agent framework space." The combined LangChain + LangGraph ecosystem is cited at 97,000+ GitHub stars (NxCode comparison, March 2026: "97K+ GitHub stars give LangChain/LangGraph the edge in production tooling"). Graph-of-state-machines model is exactly what you want for orchestrating ingest/classify/integrate pipelines with checkpointing, human-in-loop, and durable execution. **Strong pick for your orchestrator.**
- **AutoGen** — Microsoft is sunsetting it in favor of **Microsoft Agent Framework** (announced late 2025); AutoGen only gets bug fixes. Migrate if you've started here.
- **CrewAI** — role-based, easy to start, weak logging makes debugging painful, hard to push past prototypes. Built on LangChain so dependency surface is large.
- **Smolagents** (Hugging Face, ~26.3k stars, Apache 2.0) — README: "smolagents is a library that enables you to run powerful agents in a few lines of code… ✨ Simplicity: the logic for agents fits in ~1,000 lines of code." First-class CodeAgent (LLM emits Python rather than JSON tool calls), sandboxed via E2B/Modal/Docker/Pyodide. Excellent for sub-agents that need to compose tools dynamically.
- **PocketFlow** (The-Pocket/PocketFlow, by Zachary Huang) — README: "Pocket Flow is a 100-line minimalist LLM framework. Lightweight: Just 100 lines. Zero bloat, zero dependencies, zero vendor lock-in." Multi-language ports. Useful as reference design or for embedding inside another framework.
- **DSPy** (v3.2.1 on PyPI, May 5, 2026; legacy `dspy-ai` 3.1.3, Feb 2026; Stanford NLP; MIT; Python ≥3.11) — *"Declarative Self-improving Python."* Not really a multi-agent framework; it optimizes prompts and weights for LM pipelines. Pair with LangGraph: DSPy compiles each node's prompt, LangGraph orchestrates the graph. This is the under-discussed power-combo of 2026.

**Opinionated pick:** LangGraph as the orchestrator (your stated choice is right), Smolagents for sub-agents that need to write code, DSPy to optimize the actual prompts.

#### Web research + extraction
- **Crawl4AI** (unclecode/crawl4ai, v0.8.5, Apache 2.0) — fastest-growing crawler in 2025; LLM-native output (markdown by default); shadow DOM and anti-bot fixes in 0.8 series. README sponsorship banner reads: "After powering 51K+ developers and 1 year of growth" and Crawl4AI describes itself as "the most-starred crawler on GitHub." **Best pick.**
- **Firecrawl self-hosted** (firecrawl/firecrawl, AGPL-3.0 core; Firecrawl's own marketing cites "over 70,000 GitHub stars") — self-hosting works but the closed "Fire-engine" anti-bot module is unavailable, per the project's SELF_HOST.md: "Limited Access to Fire-engine… more complex scenarios might require additional configuration or might not be supported."
- **Browser-use** (browser-use/browser-use, MIT, **93.8k stars per the GitHub org page**) — tagline: "🌐 Make websites accessible for AI agents. Automate tasks online with ease." Note: March 24, 2026 litellm supply-chain attack forced browser-use to remove litellm from core dependencies — verify your version. Use when scraping requires interaction, not bulk extraction.
- **Trafilatura** — Python article extraction, low-fuss, no JS. Combine with httpx for static pages.
- **Newspaper4k** — Newspaper3k successor; article-focused extraction.

**Opinionated stack:** Crawl4AI for general web, Browser-use for interactive sites, Trafilatura for clean-text fallback.

#### Ingestion + chunking
- **Docling** (docling-project, LF AI & Data Foundation, started by IBM Research Zurich; v2.93.0 on PyPI May 2026; **59.7k stars, 4.1k forks** per the docling-project GitHub org page; MIT) — *the* open-source winner for PDF/DOCX/PPTX/XLSX/HTML/images/audio/LaTeX. DocLayNet for layout + TableFormer for tables. Slightly slower because models run locally but accuracy is excellent on tables. Per the Docling org page: "Get your documents ready for gen AI."
- **Unstructured.io** — solid but slower than Docling (51s for 1 page vs Docling's seconds, per Procycons benchmark), inconsistent on complex tables.
- **MarkItDown** (Microsoft) — fastest PDF-to-Markdown, weaker on tables and images. Good for trivial conversions.
- **LlamaParse** — best on complex nested tables, but cloud-leaning (the local mode is partial).
- **Kreuzberg** — 71MB install vs Docling's 1GB+; 35 files/second; great for ingestion at volume of simple docs (per nhirschfeld's 2025 dev.to benchmark on 94 documents).
- **Megaparse** — multimodal-friendly newcomer.

**Opinionated pick:** Docling for quality on mixed content; Kreuzberg for high-throughput simple docs. MarkItDown as the trivial first pass for clean PDFs.

#### CLI + lightweight UI
- **Typer** — modern CLI on top of Click; type-hint driven. Pick this.
- **Textual** (Textualize, ~35.6k stars, MIT) — *"The lean application framework for Python. Build sophisticated user interfaces with a simple Python API. Run your apps in the terminal and a web browser."* Now web-deployable too. **Use this.**
- **Gradio** local — fastest path to a web UI; good for review/labeling tasks.
- **Streamlit** local — heavier; fine for dashboards.

**Opinionated pick:** Typer for CLI, Textual for primary TUI, Gradio for one-shot inspection UIs.

#### Categories the brief missed
- **File watchers / OS integration:** `watchdog` (Python) for filesystem events; on Windows use the WinAPI bindings rather than polling.
- **Schema migration tools for graphs:** there are no good ones — this is part of why ontology drift kills KGs. Roll your own versioned schema in SQLite metadata; treat each schema change as a migration script + a `LOT4KG`-style change-log entry in the graph itself.
- **Graph visualization:** `pyvis`, `Cytoscape.js`, or for the web `Sigma.js`. For local, **kglab** + NetworkX + matplotlib for ad-hoc; **memgraph-lab** if you can stomach Docker.
- **Local LLM serving:** Ollama is the obvious choice. Qwen 3 is at `ollama.com/library/qwen3` — Ollama's page describes it as "the latest generation of large language models in Qwen series, with newly updated versions of the 30B and 235B models." Gemma 3 is at `ollama.com/library/gemma3` with 270M/1B/4B/12B/27B variants; Ollama's library page: "The Gemma 3 models are multimodal—processing text and images—and feature a 128K context window with support for over 140 languages." Requires Ollama ≥0.6. **llama.cpp directly** if you want finer GPU offload control. **vLLM** if you can run CUDA in long-running mode. **LM Studio** if you want a GUI.
- **MCP (Model Context Protocol)** — Anthropic's open protocol for tool/data servers. Worth designing your knowledge OS to expose itself *as* an MCP server so Claude Code, Cursor, and any future client can talk to it. khoj-ai, flepied/second-brain-agent, and Karpathy's pattern all converge here.
- **Evaluation harnesses:** RAGAS, DeepEval, Promptfoo for testing retrieval quality. Without these you can't tell if your "self-improving" system is actually improving.
- **Provenance / lineage:** every assertion in the graph should carry (source URI, extractor version, confidence, timestamp). The Cyc lesson and the ontology-drift literature both converge here. SQLite is your provenance store.

## Details

### What to steal directly
- **Schema.org** as your seed entity-type vocabulary.
- **PersonalAI (arXiv:2506.17001) retrieval design**: keep multiple traversal algorithms (A*, BFS-with-PPR, beam) and rerank — *don't* commit to one.
- **HippoRAG2's** Personalized PageRank seeding from query-extracted entities — small, cheap, big precision gains on multi-hop.
- **Karpathy's three operations** — ingest / query / lint — as your top-level agent commands. Lint is the secret weapon: a scheduled agent that finds contradictions, orphans, and stale claims. Karpathy himself: "Look for: contradictions between pages, stale claims that newer sources have superseded, orphan pages with no inbound links, important concepts mentioned but lacking their own page, missing cross-references, data gaps that could be filled with a web search." Most second-brain systems skip this and rot.
- **Owlready2's pattern** — Python classes that *are* OWL classes — to keep the ontology executable.
- **The Zettelkasten principle of atomicity + manual linking** — even with LLM extraction, force each entity to be re-encoded in your own words during ingestion. Per Sönke Ahrens-style writeups of Luhmann's method: "Our brains aren't good at storage, but excel at connection and creation. Leave storage to the slip box, keep connection and creation for the brain. This is why he insisted on 'rewriting in own language'—the process of rewriting is creating connections."
- **The CLAUDE.md / AGENTS.md schema-as-instructions pattern** from the LLM Wiki — your ontology should be readable by your LLM, not buried in code.

### Where everyone gets stuck (and you will too)
1. **Entity resolution.** "John Smith" the author vs "John Smith" the colleague. Plan for it from day one: stable IDs + canonical-name table + LLM disambiguation pass triggered on ambiguity. Confidence-weighted merges, never destructive.
2. **Ontology evolution.** The schema *will* change. Build versioning in from week one (the LOT4KG methodology by Pernisch et al. 2024 is the only published methodology that takes this seriously).
3. **Ingestion of mixed content.** PDFs with tables, emails with threads, audio with multiple speakers — every modality needs its own extractor. Docling buys you ~80% coverage; the last 20% is hand-rolled.
4. **Maintenance fatigue.** This kills every PKM tool. The lint agent must reduce maintenance, not add to it.
5. **The cold-start problem.** A self-improving system with nothing in it learns nothing. Plan to dump 100–500 sources from existing notes/bookmarks before the first improvement loop has anything to do.

### What patterns separate 10-year survivors from 2-year deaths
| Survivor trait (Obsidian, TheBrain, Logseq, Zettelkasten) | Death trait (Roam, Mem original, Rewind) |
|---|---|
| Local files, plain formats | Cloud-locked, proprietary format |
| Slow product velocity, stable | "We'll replace Google" rhetoric |
| User owns data, easy export | API gated behind enterprise tier |
| Minimum viable graph (one note ↔ one ID + tags + free-text links) | Forced ceremony (schemas, formal types) before first value |
| Survives when neglected for 6 months | Rots without daily curation |

### The Apple-Kuzu decision
You have four options:
1. **Use archived Kuzu v0.11.3, pin it.** Works for years, but no security or perf updates. Acceptable for purely personal/offline use.
2. **Track LadybugDB or bighorn fork.** Trade familiarity for community uncertainty. LadybugDB's marketing site claims: "Kuzu's open source development stopped post-acquisition. No new features, bug fixes, or community support… LadybugDB carries forward the Kuzu vision with active development." It is a brand-new project, unproven.
3. **Swap to DuckDB + DuckPGQ + vss.** Loses Cypher; gains a thriving project, single embedded engine for graph + vector + tabular. Strongest pragmatic bet.
4. **Swap to NetworkX in-memory + SQLite persistence.** Loses Cypher and scale; gains simplicity. Fine if your graph stays under ~1M edges (most personal graphs will for years).

Recommend option 3, with option 4 if you want extreme minimalism.

### Contrarian gut-check: do you even need a knowledge graph?
The Karpathy LLM-Wiki pattern is the most credible "no" argument in 2026. At 100 sources / hundreds of pages / a few hundred thousand words, a git repo of markdown files with an LLM as librarian *outperforms* a KG+vector+ontology stack on time-to-insight per dollar. Karpathy himself caps the pattern at "moderate scale (~100 sources, ~hundreds of pages)"; Sathish Raju quantifies it further: "Karpathy runs his wiki at roughly 100 articles and 400,000 words. At that size, the index file fits in a context window and navigation by index is essentially a directory listing. The 'bye bye RAG' framing quietly assumes that what works at 100 pages works at 10,000. It does not." The honest case for your stack only kicks in when:
- You're past ~1,000 sources or ~1M tokens of derived content.
- You need typed queries ("show all projects by collaborators I worked with at company X in 2023").
- You want the system to do *inference* (deduce facts not stated), not just retrieval.
- You care about provenance and contradiction detection across thousands of assertions.

If you're not sure you'll hit those bars within a year, build the LLM-Wiki baseline first and add structure where pain emerges. This is the most actionable de-risking move available.

## Recommendations

**Stage 1 — Decide the foundation (this week).**
1. **Resolve the Kuzu question now.** Default to DuckDB + DuckPGQ + sqlite-vec or LanceDB unless you have a strong Cypher preference. If you stick with Kuzu, fork v0.11.3 to your own GitHub today; treat that fork as the supplier.
2. **Build the Karpathy-LLM-Wiki baseline first** (one weekend). Obsidian vault + Claude Code + an `AGENTS.md`. Use it for a month. This is your scaffolding and your benchmark.
3. **Pick embedders:** bge-m3 + nomic-embed-text via Ollama. Pin versions.

**Stage 2 — Wrap the baseline in structure (weeks 2–6).**
4. **Add LanceDB + sqlite-vec hybrid** over the markdown corpus for BM25+dense retrieval.
5. **Add SQLite for system metadata + provenance** (every assertion: source, extractor, timestamp, confidence).
6. **Layer Owlready2 over a subset** — start with people, projects, sources, concepts. Five types is enough.
7. **Build the ingest pipeline with Docling + Crawl4AI**; emit normalized markdown into `raw/` and structured entities into your graph DB.
8. **Use LangGraph for orchestration**, Claude API as the planner, Ollama-served Qwen 3 / Gemma 3 12B for sub-agents (extraction, classification, reranking).

**Stage 3 — Self-improvement loop (months 2–4).**
9. **Implement the lint agent** (the secret weapon): scheduled run that flags contradictions, orphans, stale claims, missing back-references. Output to a review queue, never auto-mutates without confirmation.
10. **Versioned ontology evolution** using the LOT4KG pattern: every schema change is a logged migration with SHACL-style shapes for validation.
11. **Bayesian confidence per assertion** + active-learning loop: when confidence is low and the assertion is near a query, ask the human.
12. **Evaluation harness** (RAGAS or DeepEval over a hand-built question set) — without this you cannot tell if "self-improvement" is improvement or drift.

**Benchmarks that would change the plan:**
- If your corpus stays under ~200 sources for 6 months → kill the KG layer, keep only the markdown + retrieval stack. Karpathy is right.
- If lint-agent surfaces fewer than ~1 useful contradiction per 100 sources → your schema is too loose; tighten the ontology.
- If entity-resolution precision drops below 95% on a spot-check set of 100 entities → stop adding entity types and invest in disambiguation.
- If Ollama-served sub-agents fail extraction on >20% of new sources → either upgrade to a 14B–32B Qwen 3 variant or route those calls to Claude.
- If you stop using the system for 2 weeks and don't miss it → the system is failing the survivor test. Simplify.

**Things to explicitly NOT build:**
- A universal upper ontology. BFO/SUMO/DOLCE are intellectual traps at personal scale.
- Real-time anything. Batch is fine. Latency budgets in PKM are minutes, not milliseconds.
- A custom UI before month 4. Typer + Textual + Obsidian as front-ends are enough.
- "Always-on capture" (Rewind-style). The privacy and consent surface area is poisonous, and Meta's Limitless acquisition validates that even the best-funded version of this lost the bet.
- Your own embedding model.
- Multi-user features. The moment this is for "you and your team," it's a different product.

## Caveats

- **Kuzu is the single biggest project-risk.** Treat the archived status as a forcing function, not an inconvenience.
- **Star counts and tool comparisons in this report come from multiple secondary sources** (encore.dev, 4xxi, milvus.io, third-party blogs, and direct GitHub org pages) and disagree by ~20% across sources. Treat exact figures as approximate; the relative ranking is what matters.
- **The "27% of organizations have KGs in production" figure cited in some industry coverage could not be independently verified** against a primary Google Cloud 2025 source; the closest independently sourced figure is from improvado.io's Enterprise Knowledge Graph guide (2026): "fewer than 15% of enterprises have moved EKG projects beyond pilot stage." Both numbers point to the same conclusion (KG adoption stalls at pilot), but neither should be quoted as an exact statistic.
- **GraphRAG benchmarks are still unsettled.** Recent papers (Han et al. 2025; "When to use Graphs in RAG", arXiv:2506.05690) show vanilla RAG often beats GraphRAG on factual QA. Your stack will only pay back its complexity on multi-hop, time-sensitive, or contradiction-resolution tasks. Plan to evaluate, not assume.
- **The "self-improving" promise is the riskiest claim.** No published personal system has demonstrated durable self-improvement over years; AriGraph/PersonalAI/HippoRAG2 show short-horizon gains. Treat "self-improvement" as a research bet, not an engineering deliverable.
- **Karpathy's LLM-Wiki ceiling is real**: ~100 sources / ~400k words is roughly where index-file-as-routing-table starts to fail. Plan for it.
- **The Owlready2 reasoner (HermiT/Pellet) requires a JVM** unless you use the `pyowlready2` fork (which strips Java reasoners). Be aware on a pure-Windows deployment.
- **Ollama performance on Windows** is good but not great; if performance becomes a bottleneck, llama.cpp directly or LM Studio's server mode tends to outperform.
- **The litellm supply-chain incident (March 2026)** is a reminder that the agent-framework dependency graph is large and fragile. Pin versions, prefer frameworks with smaller deps (Smolagents, PocketFlow) for security-sensitive nodes.
- **Several cited Medium/blog posts** (Atlas, Storyflow, MindStudio) are product-marketing thinly disguised as comparisons. Their factual claims about tool features are usually right; their recommendations are not neutral.
- **The PersonalAI paper, while the closest academic match to your design, is from a Sberbank-funded Russian lab** (Skoltech + Sberbank + AIRI); not a reason to ignore it, but worth knowing about institutional context and reproducibility constraints under current export-control regimes.
- **LangGraph release numbering**: this report cites v1.1.10 as the current release on the GitHub releases page (May 2026); the v1.2.x designation seen in some third-party writeups appears to refer to the `langgraph-prebuilt` companion package (1.0.12), not langgraph core. Verify the version you pin against the official changelog at changelog.langchain.com.