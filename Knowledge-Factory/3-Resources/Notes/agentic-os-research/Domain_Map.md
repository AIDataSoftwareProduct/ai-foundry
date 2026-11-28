# Domain Map — The Master Taxonomy

> The living index of every domain I operate in. This is the top-level map of content (MOC) for the Knowledge Library. Every note, source, entity, and artifact in the OS should be classifiable against this tree.
>
> **Identity anchor:** Builder–Operator–Analyst. Not manager-consultant framing. Talks openly about tech, models, and AI used.

**How to use this map (faceted, not hierarchical):** an item is not filed *under one* branch — it gets coordinates *across* facets. A note on "LangGraph orchestration for PM workflows" = Domain: `Agentic AI` + Craft: `Product` + Thinking: `Systems` + Type: `tool-evaluation`. The tree below defines the vocabulary; Obsidian tags and Dex entities are the coordinates.

**Status legend:** 🟢 active strength · 🟡 developing · 🔴 known gap

---

## Facet 1 — Craft Domains (what I practice)

### 1.1 Product 🟡
- Product strategy, positioning, framing
- Roadmapping, prioritization, trade-off analysis
- Specs / PRDs, acceptance criteria, success metrics
- Competitive analysis, market flows, battle cards
- AI-product specifics: eval-driven product loops, model selection as product decision
- *Sources:* Library → Business & Management; The Pivot Phrasebook; agentic-pm-report

### 1.2 Business Analysis 🟢
- Requirements engineering, elicitation, process mapping
- BABOK / IIBA standards
- Process redesign (tool-driven BPR), gap analysis
- Stakeholder analysis, RACI, operating models
- *Sources:* Library → BABOK v3, IIBA Standard, BPR study docx

### 1.3 UX & Design 🟡
- Usability heuristics (Krug), information architecture
- Design thinking, designing for growth
- UX of AI/agentic interfaces (conversation design, trust, handoff moments)
- *Sources:* Library → Design and Software; Design Thinking books

### 1.4 Research 🟡
- Deep research method: source triangulation, claim extraction, provenance
- User research, synthesis, insight ranking
- Academic literature workflow (arXiv → normalized notes → claims)
- *Sources:* Knowledge/Inbox/ research artifacts; Dex claims pipeline

### 1.5 Documentation & Knowledge Bases 🟢
- Technical writing: ADRs, changelogs, decision logs, runbooks
- Knowledge-base architecture: source-of-truth vs derived layers
- PKM theory: Zettelkasten, PARA, LLM-Wiki (Karpathy pattern), faceted classification (Ranganathan)
- *Sources:* Agentic Knowledge OS Theory; Dex docs/ discipline

### 1.6 Innovation & Strategy 🟡
- Business model design, growth design
- Strategic frames: Wardley-style positioning, moats, nexus thinking
- AI–Data innovation nexus: where data assets + AI capability + workflow pain intersect
- *Sources:* Library → Business & Management, strategy essentials

---

## Facet 2 — Technical Domains (what I build with)

### 2.1 AI / LLM 🟢
- Model landscape: open vs closed LLMs, model catalogs, capability tiers
- Prompting, context engineering, RAG (vector, hybrid BM25, GraphRAG)
- Embeddings, retrieval quality, "lost in the middle", reranking
- Evals: retrieval evals, synthesis grounding, LLM-as-judge
- *Sources:* Dex → llm-catalog, open-llms; LLM Engineers Handbook; NLP w/ Transformers

### 2.2 Agentic Systems 🟢
- Orchestration patterns: orchestrator–worker, pods, blackboard, handoff envelopes
- Frameworks: LangGraph, Claude Agent SDK, Smolagents, DSPy
- Multi-agent theory: coordination saturation (~4/layer), context isolation, MAST failure taxonomy
- Agent ops: guardrails, quality gates, chroniclers, eval runners (→ Agent_Dex roles)
- MCP, tool design, skills
- *Sources:* ML-team multi-agent architecture artifact; practical guide to building agents; Agent_Dex itself

### 2.3 Machine Learning 🟡
- Classical ML (scikit-learn), deep learning (Goodfellow), generative (GANs, diffusion, transformers)
- ML math foundations
- MLOps lifecycle: framing → data → features → model → eval → deploy → monitor
- *Sources:* Library → AI and ML shelf

### 2.4 Data Engineering 🟡
- Pipelines, ingestion, normalization, CDC
- Storage: SQLite, DuckDB, vector DBs (LanceDB, sqlite-vec), graph DBs (post-Kuzu landscape)
- Schema design, metadata promotion rules (→ dex_schema_curator)
- *Sources:* Fundamentals of Data Engineering; Dex schema + rebuild pipeline

### 2.5 Analytics & Data Science 🟢
- BI, KPI design, variance analysis, finance analytics
- Storytelling with data, visualization
- Data science for business decisions
- *Sources:* Library → Data and Analytics; Finance Analytics docx files

### 2.6 Databases & Knowledge Graphs 🟡
- Relational modeling, FTS, indexing
- Knowledge graphs: property graphs vs RDF, ontologies (OWL, Owlready2), entity resolution, ontology drift
- *Sources:* Agentic Knowledge OS Theory Parts 2–3; schemas/dex.sql

### 2.7 Software Engineering & CS 🟡
- Clean architecture, system design, API contracts
- CS foundations: algorithms (graph traversal, PageRank), data structures
- Git/CI discipline, local-first software
- *Sources:* Clean Architecture; Dex repo CI

### 2.8 Automation & Orchestration 🟡
- Workflow automation, scheduled agents, cron-driven knowledge ops
- Pipeline orchestration (LangGraph state machines)
- Human-in-the-loop checkpoints
- *Sources:* Workflows/LangGraph/council_of_llms.py (seed)

---

## Facet 3 — Thinking Layer (how I reason)

### 3.1 Strategic Thinking 🟡
- Positioning, framing, reframing; competitive dynamics; second-order effects

### 3.2 Systems Thinking 🟢
- Stocks/flows, feedback loops (Meadows); Viable System Model (Beer); stability–plasticity dilemma

### 3.3 Operations Thinking 🟡
- Throughput, bottlenecks, supply chain; process capability; cost structures

### 3.4 Mental Models & Frameworks 🟡
- DIKW pyramid, faceted classification, spreading activation, cognitive load
- Decision frameworks: one-way vs two-way doors, expected value, inversion
- *Rule:* every framework adopted gets a note here with "when it applies / when it lies"

### 3.5 Analysis Craft 🟢
- Claim extraction with provenance, triangulation, confidence labeling
- Framing → hypothesis → evidence → synthesis loops

---

## Facet 4 — Knowledge Ops (the OS itself, meta)

- **Capture** → `Knowledge/Inbox/` (raw, unprocessed)
- **Classify** → this map (assign facet coordinates)
- **Store** → `Knowledge/` (processed notes) + `Library/` shelf (raw PDFs, outside vault)
- **Index** → Dex (entities, claims, edges, dex.db)
- **Apply** → agents act on knowledge + `Knowledge/Templates/` (outputs)
- **Maintain** → quality gates, evals, chronicle (the anti-drift discipline)

---

## Item types (the "Type" facet)

`source` (PDF/paper/article) · `note` (processed insight) · `entity` (tool/model/company/person/concept) · `claim` (sourced assertion) · `framework` (reusable thinking tool) · `artifact` (PRD, brief, analysis I produced) · `decision` (ADR) · `experiment` (run with results)

---

*Maintenance rule: when a new topic doesn't fit this tree, the tree changes — in the same commit as the note that broke it. Review quarterly for drift (the #1 killer per the Theory doc).*
