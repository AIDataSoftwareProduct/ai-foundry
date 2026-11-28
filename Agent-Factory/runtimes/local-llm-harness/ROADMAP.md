# EDGE — Roadmap
*Innovation project — open / local AI. Portfolio: `PRJ-20260621-001` (program `PGM-20260621-001`). Listed under "Innovation Projects" in the [Agentic Project OS roadmap](../ROADMAP.md). Updated 2026-06-21.*

> **EDGE is an innovation project, not a roster agent.** It explores open + local AI — models, runtimes, and tokenomics — to learn what local-first generation makes possible, and may inform future agent capabilities. Uses the standard roadmap format: Current State (As-Is) · In Progress · Planned Improvements · Future State (To-Be). Full thesis in [`GOAL.md`](GOAL.md).

## What it is (one line)
A local-LLM tokenomics harness — push heavy generation onto free on-device models (qwen2.5-coder:7b, qwen3.5) and spend frontier tokens only on orchestration, contracts, and QC. **Strong harness, weak model:** Python assembles context, runs tools, and verifies; the local model only turns a finished prompt into text.

## Current State (As-Is)
- Operational harness: `core/` (tool-loop, pipeline, agents, llm, tools, db), pipelines (`build_code`, `research_note`), role prompts (coder/critic/extractor/reasoner), `kb/`.
- Ollama backend (`http://127.0.0.1:11434/v1`); local models drive every run. Verification by execution (the interpreter is the critic).

## In Progress
- Hitting the **v0.2 Definition of Done**:
  - Ollama backend + `python edge.py health` reports the loaded model.
  - `coder` agent on qwen2.5-coder:7b; reasoning roles on qwen3.5.
  - `build_code` self-correcting loop: assemble-context → generate → run → feed traceback back → repeat to pass or step bound.
  - **One real task end-to-end at zero cloud tokens** (write → run → self-fix → commit).
  - Cloud (Claude/Kimi) wired as an *optional* `reviewer`, off by default.

## Planned Improvements
- Mature the `research_note` pipeline; enforce **output contracts/schema** on local generation (push consistency into code, not the cloud).
- Grow `kb/` for prompt assembly.
- **Hand verified artifacts + research notes back to Dex** as provenance-clean sources (close the loop into the blackboard).
- Local-output **eval harness** (hallucination/error catch rate) — coordinate with Helm.

## Future State (To-Be)
A reliable local-first execution runtime where ~all generation is free on-device and the cloud spends tokens only on decisions and checks — a 500-line artifact costs ~0 cloud output tokens. Verified output flows back into the blackboard for the rest of the OS.

## Hard constraints (from GOAL.md)
- RTX 3050 Laptop, **4GB VRAM**; 16GB RAM (RAM-bound). **4–9B models only**, must fit without paging. Slow is fine; unverified is not.

## Recently shipped
- EDGE added as the local-LLM tokenomics harness (`core/` tool-loop + pipelines, `prompts/`, `kb/`).
- 2026-06-21 — Today's Warp/Ollama session validated EDGE's premise: Warp routes local models through its cloud and caps custom-endpoint context, reinforcing EDGE's local-first, code-orchestrated design. Indexed in Dex as `warp-local-llm-stack`.

## Links
- Thesis: [`edge/GOAL.md`](GOAL.md) · Core: [`core/tool_loop.py`](core/tool_loop.py), [`core/pipeline.py`](core/pipeline.py) · Pipelines: [`pipelines/`](pipelines/) · Master: [`ROADMAP.md`](../ROADMAP.md)
