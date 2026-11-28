"""EDGE agents — an "agent" is just a named (prompt, model, format, reasoning) tuple.

No autonomy. No decision-making. Each agent is a narrow text transformer.
The orchestrator chains them; the agents never choose what runs next.

To swap in a specialist model later, change ONE field here. The pipeline
code never changes. v0.1 points every agent at whatever is loaded on :8080,
but the per-role model field is honored if you run a multi-model setup
(llama-swap) later.
"""
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")


# role -> config. Models are real Ollama tags (backend = Ollama :11434).
# Tokenomics tiers (all local, all free):
#   coder                       -> qwen2.5-coder:7b  (code/scripts/encoding)
#   reasoner/synth/critic/...   -> qwen3.5:latest    (reasoning/extraction)
# Cloud reviewer stays OPTIONAL and off by default — see pipelines.
CODER = "qwen2.5-coder:7b"
REASONER = "qwen3.5:latest"

AGENTS = {
    "extractor": {"prompt": "extractor", "model": REASONER, "fmt": "json",
                  "reasoning": None, "best_of": 1},
    "reasoner":  {"prompt": "reasoner",  "model": REASONER, "fmt": "text",
                  "reasoning": "high", "best_of": 1},
    "synth":     {"prompt": "synth",     "model": REASONER, "fmt": "text",
                  "reasoning": None, "best_of": 1},
    "critic":    {"prompt": "critic",    "model": REASONER, "fmt": "json",
                  "reasoning": "medium", "best_of": 1},
    "refiner":   {"prompt": "refiner",   "model": REASONER, "fmt": "text",
                  "reasoning": None, "best_of": 1},
    "coder":     {"prompt": "coder",     "model": CODER, "fmt": "text",
                  "reasoning": None, "best_of": 1},
}


def get(name: str) -> dict:
    cfg = dict(AGENTS[name])
    cfg["system"] = load_prompt(cfg["prompt"])
    cfg["name"] = name
    return cfg
