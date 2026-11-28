"""EDGE tool loop — Python controls iteration; the model proposes one call.

This is the reliable pattern for local tool calling. The model never has to
hold a multi-step plan in its head. Each turn it sees the conversation so far
and either (a) proposes ONE tool call, or (b) gives a final answer. Python
executes the tool, appends the result, and loops. The loop bound, the history,
and the stop condition all live in code — not in the model.
"""
import json
import time
import urllib.request
from . import tools, db

EP = "http://127.0.0.1:11434/v1/chat/completions"  # Ollama OpenAI-compatible


def _post(payload, timeout=180):
    req = urllib.request.Request(
        EP, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer sk-local"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def run(goal: str, tool_names=None, *, model="qwen3.5:latest", max_steps=8, verbose=True):
    """Run a tool-using task to completion. Returns (final_text, transcript)."""
    conn = db.connect()
    try:
        with db.run(conn, "tool_loop", goal) as r:
            return _loop(conn, r, goal, tool_names, model, max_steps, verbose)
    finally:
        conn.close()


def _loop(conn, r, goal, tool_names, model, max_steps, verbose):
    run_id = r.id
    schemas = tools.schemas(tool_names)
    messages = [
        {"role": "system", "content":
         "You complete the user's task using the provided tools. Call ONE tool "
         "at a time. After you have enough information, reply with a final "
         "answer and no tool call. Do not guess values you can look up."},
        {"role": "user", "content": goal},
    ]
    if verbose:
        print(f"\n=== TOOL LOOP {run_id} ===\nGOAL: {goal}\n")

    final = ""
    for step in range(1, max_steps + 1):
        payload = {"model": model, "messages": messages, "tools": schemas,
                   "tool_choice": "auto", "temperature": 0.2}
        t0 = time.time()
        resp = _post(payload)
        lat = int((time.time() - t0) * 1000)
        msg = resp["choices"][0]["message"]
        calls = msg.get("tool_calls")

        if not calls:
            final = msg.get("content") or ""
            db.log_call(conn, run_id, step, "assistant", model, None, "text",
                        json.dumps(messages[-1])[:500], final, lat, "final")
            if verbose:
                print(f"[{step}] FINAL ({lat}ms):\n{final}\n")
            break

        # execute the (first) proposed call; append assistant + tool result
        call = calls[0]
        fn = call["function"]["name"]
        args = json.loads(call["function"]["arguments"] or "{}")
        result = tools.execute(fn, args)
        if verbose:
            print(f"[{step}] {fn}({json.dumps(args)}) -> {result[:100]}"
                  f"{'...' if len(result) > 100 else ''}  ({lat}ms)")

        db.log_call(conn, run_id, step, f"tool:{fn}", model, None, "tool",
                    json.dumps(args), result, lat, "ok")
        messages.append({"role": "assistant", "content": None, "tool_calls": [call]})
        messages.append({"role": "tool", "tool_call_id": call.get("id", ""),
                         "name": fn, "content": result})
    else:
        final = "(stopped: hit max_steps)"
        r.status = db.FAILED  # OBS-002: hitting the step limit is not success
        db.log_failure(conn, run_id, db.MAX_STEPS, f"no final answer after {max_steps} steps")
        if verbose:
            print(f"[!] {final}\n")

    return final, messages
