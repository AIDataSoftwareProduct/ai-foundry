"""EDGE build_code — self-correcting local code generation.

Tokenomics: the LOCAL model writes every line. Verification is free and local
(the Python interpreter runs the code). Zero cloud tokens. The loop, the
history, and the stop condition live in Python — the model only generates.

Loop:  generate (local) -> run it -> on error, feed traceback back -> repeat.
"""
import subprocess
import sys
import tempfile
import time
from core import llm, db, agents


def _strip_fences(code: str) -> str:
    """7B models often wrap output in ```python fences despite instructions."""
    code = code.strip()
    if code.startswith("```"):
        lines = code.splitlines()[1:]                  # drop opening fence
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]                         # drop closing fence
        code = "\n".join(lines)
    return code


def run(task: str, context: str = "", *, max_attempts: int = 4,
        verbose: bool = True) -> tuple[str, bool, int]:
    """Generate code for `task`, run it, self-correct from errors.
    Returns (final_code, passed, attempts_used)."""
    conn = db.connect()
    try:
        with db.run(conn, "build_code", task) as r:
            return _attempts(conn, r, task, context, max_attempts, verbose)
    finally:
        conn.close()


def _attempts(conn, r, task, context, max_attempts, verbose):
    run_id = r.id
    ag = agents.get("coder")

    base = f"TASK:\n{task}\n"
    if context:
        base += f"\nCONTEXT (use only what is shown here):\n{context}\n"
    base += "\nReturn ONE complete, runnable Python script that proves it works "
    base += "(include asserts or prints). Code only."

    if verbose:
        print(f"\n=== BUILD {run_id} ===\nTASK: {task}\n")

    code, error = "", None
    for attempt in range(1, max_attempts + 1):
        user = base
        if error:
            user += (f"\n\nYour previous attempt FAILED with this error:\n{error}\n"
                     "Return the full corrected script. Fix exactly this error.")

        out, lat = llm.call(ag["system"], user, model=ag["model"])
        code = _strip_fences(out)
        db.log_call(conn, run_id, attempt, "coder", ag["model"], None, "text",
                    user, code, lat, "gen")

        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False,
                                         encoding="utf-8") as f:
            f.write(code)
            path = f.name

        t0 = time.time()
        try:
            proc = subprocess.run([sys.executable, path], capture_output=True,
                                  text=True, timeout=30)
            rc, out_s, err_s = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired:
            rc, out_s, err_s = 1, "", "TimeoutExpired: script ran >30s"
        rlat = int((time.time() - t0) * 1000)

        if rc == 0:
            db.log_call(conn, run_id, attempt, "exec", "python", None, "tool",
                        path, out_s, rlat, "ok")
            if verbose:
                print(f"[{attempt}] PASS ({lat}ms gen / {rlat}ms run)\n"
                      f"--- output ---\n{out_s.strip()}\n")
            return code, True, attempt

        error = (err_s or out_s).strip()[-1500:]
        call_id = db.log_call(conn, run_id, attempt, "exec", "python", None, "tool",
                              path, error, rlat, "error")
        db.log_failure(conn, run_id, db.EXEC_ERROR, error[-300:], call_id)
        if verbose:
            print(f"[{attempt}] FAIL ({lat}ms gen / {rlat}ms run) -> "
                  f"{error.splitlines()[-1] if error else 'error'}")

    r.status = db.FAILED
    db.log_failure(conn, run_id, db.MAX_ATTEMPTS, f"gave up after {max_attempts} attempts")
    if verbose:
        print(f"\n[!] gave up after {max_attempts} attempts\n")
    return code, False, max_attempts
