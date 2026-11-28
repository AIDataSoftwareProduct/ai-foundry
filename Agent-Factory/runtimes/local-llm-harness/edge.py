"""EDGE CLI — sovereign local-first knowledge pipeline runner.

Zero external dependencies. Pure Python stdlib + your local llama-server.

Usage:
  python edge.py do "<task>"                   run a tool-using task (tool loop)
  python edge.py note <slug> <source_file>   run research_note pipeline on a file
  python edge.py note <slug> -               read source from stdin
  python edge.py build "<task>"               self-correcting local code build
  python edge.py kb                            list the knowledge base
  python edge.py serve                         ensure Ollama is running
  python edge.py runs                          list recent runs
  python edge.py show <run_id>                 dump every call in a run
  python edge.py health                        check Ollama is up
  python edge.py reap [hours]                  mark runs stuck in 'running' > hours (default 1) as abandoned
"""
import sys
import json
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import pipeline, db                       # noqa: E402
from pipelines.research_note import PIPELINE        # noqa: E402

HARDWARE = ("RTX 3050 Laptop 4GB VRAM; i7-11600H 6c/12t; 16GB RAM (RAM-bound); "
            "Windows 10. Prefer models that fit RAM without paging.")


def cmd_note(slug: str, src: str):
    text = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    ctx = {"goal": slug, "slug": slug, "source": text, "hardware": HARDWARE}
    pipeline.run(PIPELINE, ctx)


def cmd_runs():
    conn = db.connect()
    rows = conn.execute(
        "SELECT run_id,pipeline,goal,status,started_at,artifact_path "
        "FROM runs ORDER BY started_at DESC LIMIT 20").fetchall()
    for r in rows:
        print(f"{r['run_id']}  {r['status']:8}  {r['pipeline']:14}  "
              f"{r['goal'][:40]:40}  {r['artifact_path'] or ''}")
    conn.close()


def cmd_show(run_id: str):
    conn = db.connect()
    rows = conn.execute(
        "SELECT step,agent,model_id,reasoning,fmt,status,latency_ms,sample_idx,"
        "input,output FROM calls WHERE run_id=? ORDER BY step,sample_idx",
        (run_id,)).fetchall()
    for r in rows:
        print(f"\n--- step {r['step']} [{r['agent']}] model={r['model_id']} "
              f"reasoning={r['reasoning']} {r['fmt']} {r['status']} {r['latency_ms']}ms ---")
        print(f"IN : {r['input'][:300]}")
        print(f"OUT: {r['output'][:600]}")
    conn.close()


def cmd_health():
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/v1/models", timeout=5) as resp:
            d = json.loads(resp.read())
            ids = ", ".join(m["id"] for m in d["data"])
            print("OK  Ollama models:", ids)
    except Exception as e:
        print("DOWN  Ollama not reachable on :11434 —", e)


def cmd_serve():
    """Check Ollama is up; if not, start it and wait for ready."""
    import subprocess
    import time
    def up():
        try:
            urllib.request.urlopen("http://127.0.0.1:11434/v1/models", timeout=3)
            return True
        except Exception:
            return False
    if up():
        print("OK  Ollama already running.")
        cmd_health()
        return
    print("Ollama down — starting `ollama serve`...")
    subprocess.Popen(["ollama", "serve"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        if up():
            print("OK  Ollama is ready.")
            cmd_health()
            return
        time.sleep(1)
    print("FAILED  Ollama did not come up in 30s.")


def cmd_do(task: str):
    """Run a tool-using task through the Python-controlled tool loop."""
    from core import tool_loop
    final, _ = tool_loop.run(task)
    print("\n--- RESULT ---\n" + final)


def cmd_kb():
    """List the knowledge base with draft/canon status."""
    kb = Path(__file__).resolve().parent / "kb"
    if not kb.is_dir():
        print("(no kb/ yet)")
        return
    files = sorted(kb.glob("*.md"))
    if not files:
        print("(kb/ is empty)")
        return
    for f in files:
        head = f.read_text(encoding="utf-8", errors="replace")[:400]
        status = "canon" if "status: canon" in head else "draft"
        title = f.stem
        for line in head.splitlines():
            if line.startswith("title:"):
                title = line.split(":", 1)[1].strip()
                break
        print(f"[{status:5}] {f.name:40} {title}")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    cmd, rest = args[0], args[1:]
    if cmd == "note" and len(rest) == 2:
        cmd_note(rest[0], rest[1])
    elif cmd == "build" and rest:
        from pipelines import build_code
        code, ok, n = build_code.run(" ".join(rest))
        print(f"\n{'PASSED' if ok else 'FAILED'} after {n} attempt(s).")
    elif cmd == "do" and rest:
        cmd_do(" ".join(rest))
    elif cmd == "serve":
        cmd_serve()
    elif cmd == "kb":
        cmd_kb()
    elif cmd == "runs":
        cmd_runs()
    elif cmd == "show" and rest:
        cmd_show(rest[0])
    elif cmd == "health":
        cmd_health()
    elif cmd == "reap":
        conn = db.connect()
        hours = float(rest[0]) if rest else 1.0
        ids = db.reap_stale(conn, older_than_h=hours)
        conn.close()
        print(f"reaped {len(ids)} stale run(s): {', '.join(ids) or '-'}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
