# GOAL — EDGE

## The thesis: tokenomics maximization
Frontier output tokens are the expensive resource. Local generation is free.
So Edge pushes **all the heavy generation onto local models** and spends
frontier tokens **only** on the few things local models can't do reliably:
tool-calling, the agent loop, and quality control.

Every token a 7B can produce is a token I don't pay Claude/cloud to produce.

## Division of labor (non-negotiable)
**Local models (free, on-device) — do the GENERATION:**
- qwen2.5-coder:7b → code, scripts, encoding/decoding, refactors
- qwen3.5         → reasoning, extraction, synthesis, critique
- They produce the bulk of all output tokens. This is where the volume lives.

**Claude Code / cloud (paid, minimal) — does ORCHESTRATION + CONTROL only:**
- Tool-calling and the agent loop (the thing 7Bs fail at)
- Keeping local-model output consistent (schema, format, contracts)
- Evaluation: catching hallucinations and errors in local output
- Short verdicts and fixes — never long generation
- Invoked deliberately and sparingly. Most runs touch zero cloud tokens.

**Goal:** cloud spends tokens on *decisions and checks*, not on *writing*.
A 500-line artifact costs ~0 cloud output tokens because the 7B wrote it and
the cloud only said "pass" or "fix line 12."

## The one principle that makes weak models usable
**Strong harness, weak model.** Python — not the model — assembles context,
runs tools, verifies output, and controls the loop. The local model only
transforms a complete prompt into text. It never orchestrates, never fetches,
never holds a multi-step plan. Those are exactly what 7Bs fail at, so code
does them. See `core/tool_loop.py` and `core/pipeline.py`.

## Verification is free and local
Correctness is checked by **execution**, not by a smarter model. Code tasks
run the code; the interpreter is the critic. A schema error throws — it does
not need a frontier model to notice. Cloud eval is the last resort, for design
judgment execution can't check.

## Hardware reality (hard constraints)
RTX 3050 Laptop, 4GB VRAM; i7-11600H; 16GB RAM, RAM-bound. Models must fit
without paging. 4–9B only. Slow is fine; unverified is not. Backend is Ollama
(`http://127.0.0.1:11434/v1`) so local models drive every run.

## Definition of done (v0.2)
- Backend switched to Ollama; `python edge.py health` reports the loaded model.
- A `coder` agent wired to qwen2.5-coder:7b; reasoning roles on qwen3.5.
- A `build_code` pipeline: assemble-context (py) → local model generates → run
  it (py) → on error, feed the traceback back to the local model → repeat until
  it passes or hits the step bound.
- One real task completes end-to-end with **zero cloud tokens**: Edge writes a
  function, runs it, fixes its own error, and commits a passing artifact.
- Cloud (Claude/Kimi) is wired as an *optional* `reviewer` agent, off by
  default, called only when explicitly escalated.

## What Edge is NOT
Not a cloud wrapper. Not an autonomous agent roaming the filesystem. Not
dependent on any framework. Not a place where the cloud writes code the 7B
could have written. The cloud orchestrates and checks; the local models write.
