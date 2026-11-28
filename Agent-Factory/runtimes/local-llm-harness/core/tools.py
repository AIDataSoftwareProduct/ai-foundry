"""EDGE tools — real Python functions + their JSON schemas.

Each tool is a (function, schema) pair. The schema is what the model sees;
the function is what Python runs. Safe-by-default: read-only filesystem,
sandboxed math, no shell, no writes outside kb/. Add risky tools behind an
explicit approval gate later.
"""
import ast
import operator
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # Edge/

# ---- safe calculator (no eval) ----
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.USub: operator.neg}


def _calc(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        return _OPS[type(node.op)](_calc(node.left), _calc(node.right))
    if isinstance(node, ast.UnaryOp):
        return _OPS[type(node.op)](_calc(node.operand))
    raise ValueError("unsupported expression")


def calculator(expr: str) -> str:
    return str(_calc(ast.parse(expr, mode="eval").body))


def list_dir(path: str = ".") -> str:
    p = (ROOT / path).resolve()
    if ROOT not in p.parents and p != ROOT:
        return "ERROR: path outside Edge/"
    return "\n".join(sorted(x.name + ("/" if x.is_dir() else "")
                            for x in p.iterdir()))


def read_file(path: str) -> str:
    p = (ROOT / path).resolve()
    if ROOT not in p.parents:
        return "ERROR: path outside Edge/"
    if not p.is_file():
        return f"ERROR: not a file: {path}"
    return p.read_text(encoding="utf-8", errors="replace")[:4000]


# ---- registry: name -> (fn, schema) ----
def _safe(path: str) -> Path:
    """Resolve a path and ensure it stays inside Edge/. Raises on escape."""
    p = (ROOT / path).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError(f"path outside Edge/: {path}")
    return p


def make_dir(path: str) -> str:
    p = _safe(path)
    p.mkdir(parents=True, exist_ok=True)
    return f"created dir {p.relative_to(ROOT)}"


def write_file(path: str, content: str) -> str:
    p = _safe(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"wrote {len(content)} bytes to {p.relative_to(ROOT)}"


def rename_path(src: str, dst: str) -> str:
    sp, dp = _safe(src), _safe(dst)
    if not sp.exists():
        return f"ERROR: source does not exist: {src}"
    dp.parent.mkdir(parents=True, exist_ok=True)
    sp.rename(dp)
    return f"renamed {sp.relative_to(ROOT)} -> {dp.relative_to(ROOT)}"


def _schema(name, desc, props, required):
    return {"type": "function", "function": {
        "name": name, "description": desc,
        "parameters": {"type": "object", "properties": props, "required": required}}}


REGISTRY = {
    "calculator": (calculator, _schema(
        "calculator", "Evaluate an arithmetic expression",
        {"expr": {"type": "string", "description": "e.g. '47 * 89'"}}, ["expr"])),
    "list_dir": (list_dir, _schema(
        "list_dir", "List files in a directory under the Edge project",
        {"path": {"type": "string", "description": "relative path, default '.'"}}, [])),
    "read_file": (read_file, _schema(
        "read_file", "Read a text file under the Edge project",
        {"path": {"type": "string", "description": "relative path to a file"}}, ["path"])),
    "make_dir": (make_dir, _schema(
        "make_dir", "Create a directory (and parents) under the Edge project",
        {"path": {"type": "string", "description": "relative path of dir to create"}}, ["path"])),
    "write_file": (write_file, _schema(
        "write_file", "Write/overwrite a text file under the Edge project",
        {"path": {"type": "string"}, "content": {"type": "string"}}, ["path", "content"])),
    "rename_path": (rename_path, _schema(
        "rename_path", "Rename or move a file/folder within the Edge project",
        {"src": {"type": "string"}, "dst": {"type": "string"}}, ["src", "dst"])),
}


def schemas(names=None):
    names = names or list(REGISTRY)
    return [REGISTRY[n][1] for n in names]


def execute(name: str, args: dict) -> str:
    if name not in REGISTRY:
        return f"ERROR: unknown tool {name}"
    try:
        return REGISTRY[name][0](**args)
    except Exception as e:
        return f"ERROR: {e}"
