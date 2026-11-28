"""EDGE pipeline runner — the deterministic state machine.

A pipeline is a list of steps (plain dicts). Each step is either:
  - an LLM step: {"agent": "<name>", "in": "<template>", "out": "<key>"}
  - a python step: {"py": <callable>, "out": "<key>"}
  - a conditional:  {"agent": ..., "when": "<key>"}  (run only if ctx[key] truthy)

Input templates use {key} substitution from the running context dict.
Python — not the model — decides flow. The model only transforms text.
"""
from contextlib import ExitStack
import json
from . import llm, db, agents


def _render(template: str, ctx: dict) -> str:
    out = template
    for k, v in ctx.items():
        token = "{" + k + "}"
        if token in out:
            sv = v if isinstance(v, str) else json.dumps(v, indent=2, default=str)
            out = out.replace(token, sv)
    return out


def run(pipeline: dict, ctx: dict, *, verbose: bool = True) -> dict:
    """Execute a pipeline. ctx seeds inputs and accumulates outputs.
    Returns the final ctx (every step's output is a key in it)."""
    conn = db.connect()
    name = pipeline["name"]
    goal = ctx.get("goal", "")
    stack = ExitStack()
    r = stack.enter_context(db.run(conn, name, goal))  # OBS-002: always terminal status
    run_id = r.id
    ctx["_run_id"] = run_id
    if verbose:
        print(f"\n=== RUN {run_id}  pipeline={name} ===\n")

    try:
        for step_no, step in enumerate(pipeline["steps"], 1):
            # conditional gate
            when = step.get("when")
            if when and not ctx.get(when):
                if verbose:
                    print(f"[{step_no}] skipped (when '{when}' falsy)\n")
                continue

            # python step
            if "py" in step:
                ctx[step["out"]] = step["py"](ctx)
                if verbose:
                    print(f"[{step_no}] py -> {step['out']}\n")
                continue

            # LLM step
            ag = agents.get(step["agent"])
            user = _render(step["in"], ctx)
            if verbose:
                print(f"[{step_no}] agent={ag['name']} model={ag['model']} "
                      f"reasoning={ag['reasoning']} best_of={ag['best_of']}")

            if ag["fmt"] == "json":
                parsed, raw, lat = llm.call_json(
                    ag["system"], user, model=ag["model"], reasoning=ag["reasoning"])
                status = "ok" if parsed else "parse_error"
                call_id = db.log_call(conn, run_id, step_no, ag["name"], ag["model"],
                                      ag["reasoning"], "json", user, raw, lat, status)
                if not parsed:
                    db.log_failure(conn, run_id, db.PARSE_ERROR, (raw or "")[:300], call_id)
                ctx[step["out"]] = parsed
                if verbose:
                    print(f"     -> {step['out']} ({status}, {lat}ms)\n")
            else:
                if ag["best_of"] > 1:
                    out, samples, lat = llm.best_of_n(
                        ag["system"], user, ag["best_of"], llm.majority_vote,
                        model=ag["model"], reasoning=ag["reasoning"])
                    for i, s in enumerate(samples):
                        db.log_call(conn, run_id, step_no, ag["name"], ag["model"],
                                    ag["reasoning"], "text", user, s,
                                    lat // ag["best_of"], "ok", sample_idx=i)
                else:
                    out, lat = llm.call(ag["system"], user, model=ag["model"],
                                        reasoning=ag["reasoning"])
                    db.log_call(conn, run_id, step_no, ag["name"], ag["model"],
                                ag["reasoning"], "text", user, out, lat, "ok")
                ctx[step["out"]] = out
                if verbose:
                    print(f"     -> {step['out']} ({lat}ms)\n")

        # write artifact if pipeline defines one
        artifact_path = None
        if "artifact" in pipeline:
            path = _render(pipeline["artifact"]["path"], ctx)
            content = _render(pipeline["artifact"]["content"], ctx)
            from pathlib import Path
            p = Path(__file__).resolve().parent.parent / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            db.log_artifact(conn, run_id, path, content)
            artifact_path = str(p)
            if verbose:
                print(f"[artifact] wrote {p}\n")

        r.artifact_path = artifact_path
        stack.close()  # finishes the run with status ok
        if verbose:
            print(f"=== DONE {run_id} ===\n")
        return ctx
    except BaseException as e:
        stack.__exit__(type(e), e, e.__traceback__)  # logs failure, sets error/interrupted
        raise
    finally:
        conn.close()
