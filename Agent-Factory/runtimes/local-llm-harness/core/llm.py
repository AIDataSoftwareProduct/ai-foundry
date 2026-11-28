"""EDGE LLM client — zero dependencies, pure stdlib urllib.

The LLM is a pure function: (system, user, opts) -> text. No state, no flow
control. All the intelligence about *what to do* lives in the orchestrator,
not here. This is how we keep weak models reliable.
"""
import json
import time
import urllib.request
import urllib.error
from collections import Counter

DEFAULT_ENDPOINT = "http://127.0.0.1:11434/v1/chat/completions"  # Ollama OpenAI-compatible


def _post(endpoint: str, payload: dict, timeout: int = 600) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint, data=data,
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer sk-local"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call(system: str, user: str, *,
         model: str = "local",
         endpoint: str = DEFAULT_ENDPOINT,
         fmt: str = "text",            # "text" | "json"
         reasoning: str | None = None,  # None | "low" | "medium" | "high"
         temperature: float = 0.2,
         timeout: int = 600) -> tuple[str, int]:
    """Single LLM call. Returns (output_text, latency_ms)."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
    }
    if fmt == "json":
        payload["response_format"] = {"type": "json_object"}
    if reasoning:
        # llama.cpp passes this through to reasoning-capable models (e.g. gpt-oss)
        payload["reasoning_effort"] = reasoning

    t0 = time.time()
    resp = _post(endpoint, payload, timeout=timeout)
    latency = int((time.time() - t0) * 1000)
    text = resp["choices"][0]["message"]["content"] or ""
    return text, latency


def call_json(system: str, user: str, **kw) -> tuple[dict, str, int]:
    """JSON call. Returns (parsed_dict, raw_text, latency_ms).
    parsed_dict is {} on parse failure (caller decides how to handle)."""
    raw, latency = call(system, user, fmt="json", **kw)
    try:
        return json.loads(raw), raw, latency
    except json.JSONDecodeError:
        s, e = raw.find("{"), raw.rfind("}")
        if s >= 0 and e > s:
            try:
                return json.loads(raw[s:e + 1]), raw, latency
            except json.JSONDecodeError:
                pass
        return {}, raw, latency


def best_of_n(system: str, user: str, n: int, picker, **kw):
    """Self-consistency: sample n times, let `picker(list_of_outputs)` choose.
    The no-compromise quality lever — batch work can afford 3x compute.
    Returns (chosen_output, all_samples, total_latency_ms)."""
    samples, total = [], 0
    for _ in range(n):
        out, lat = call(system, user, temperature=0.6, **kw)
        samples.append(out)
        total += lat
    return picker(samples), samples, total


def majority_vote(samples: list[str]) -> str:
    """Pick the most common output (exact match). Good for short/structured."""
    return Counter(samples).most_common(1)[0][0]
