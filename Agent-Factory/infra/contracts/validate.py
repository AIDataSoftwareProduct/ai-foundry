"""Validate JSON / JSONL records against a schema in infra/contracts/.

Stdlib only for JSON and JSONL. YAML (.yaml/.yml, or the first ```yaml block in
a .md file, which is how architect returns its plan) needs PyYAML:
    uv run --no-project --with pyyaml python infra/contracts/validate.py ...

Supports the JSON Schema subset the contracts use: type (single or list),
required, properties, additionalProperties (bool or schema), items, enum,
minimum, minLength, minItems, pattern. Anything else in a schema is ignored, so
keep contracts inside this subset. A handoff_envelope's payload is also checked
against the contract its payload_schema names.

Contracts: run_record, roadmap_item, architect_plan, handoff_envelope.
roadmap_item also gets the LIFECYCLE.md stage rules (roadmap_rules).

Usage:
    python infra/contracts/validate.py run_record context/runs/2026-11.jsonl
    python infra/contracts/validate.py handoff_envelope envelope.json
    python infra/contracts/validate.py roadmap_item blueprints/librarian/ROADMAP.md
    python infra/contracts/validate.py architect_plan agents/architect/evals/outputs/run-x/a01.md
A file whose top level is a list (a roadmap) has each element checked.
Exit code 1 if any record fails; each error names the record and the field.
"""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

CONTRACTS = Path(__file__).resolve().parent

_TYPES = {
    "object": dict, "array": list, "string": str, "boolean": bool, "null": type(None),
}


def _is_type(value, name: str) -> bool:
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[name])


def load_schema(name: str) -> dict:
    return json.loads((CONTRACTS / f"{name}.schema.json").read_text(encoding="utf-8"))


def errors(value, schema: dict, path: str = "$") -> list[str]:
    out: list[str] = []
    types = schema.get("type")
    if types is not None:
        names = types if isinstance(types, list) else [types]
        if not any(_is_type(value, t) for t in names):
            return [f"{path}: expected {'|'.join(names)}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        out.append(f"{path}: {value!r} not in {schema['enum']}")
    if "minimum" in schema and _is_type(value, "number") and value < schema["minimum"]:
        out.append(f"{path}: {value} < minimum {schema['minimum']}")
    if "minLength" in schema and isinstance(value, str) and len(value) < schema["minLength"]:
        out.append(f"{path}: shorter than {schema['minLength']}")
    if "pattern" in schema and isinstance(value, str) and not re.search(schema["pattern"], value):
        out.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if "minItems" in schema and isinstance(value, list) and len(value) < schema["minItems"]:
        out.append(f"{path}: needs at least {schema['minItems']} item(s), has {len(value)}")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                out.append(f"{path}.{key}: required field missing")
        extra = schema.get("additionalProperties", True)
        for key, sub in value.items():
            if key in props:
                out += errors(sub, props[key], f"{path}.{key}")
            elif extra is False:
                out.append(f"{path}.{key}: unexpected field")
            elif isinstance(extra, dict):
                out += errors(sub, extra, f"{path}.{key}")
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for i, item in enumerate(value):
            out += errors(item, schema["items"], f"{path}[{i}]")
    return out


STAGES = ["idea", "research", "framing", "outcomes-plan", "blueprint", "execution", "evaluate", "learn", "done"]


def roadmap_rules(item: dict) -> list[str]:
    """LIFECYCLE.md gates that depend on the stage, which the schema subset can't express."""
    stage = item.get("stage")
    if stage not in STAGES:
        return []  # dropped, or an invalid stage the schema already reports
    at = STAGES.index(stage)
    gates = item.get("gates") if isinstance(item.get("gates"), dict) else {}
    rounds = [v for v in gates.values() if isinstance(v, dict)]
    if rounds:  # re-planned item: gates per round (r1, r2, ...); the last round counts
        gates = rounds[-1]
    out = []
    if at >= STAGES.index("outcomes-plan"):
        if not re.search(r"\d", str(item.get("outcome") or "")):
            out.append(f"$.outcome: stage {stage} needs an outcome with a number (outcomes before build)")
        if not item.get("evals"):
            out.append(f"$.evals: stage {stage} needs eval tasks that can fail")
    if at >= STAGES.index("blueprint") and not str(gates.get("framing", "")).startswith("approved"):
        out.append(f"$.gates.framing: stage {stage} needs the owner's framing approval")
    if at >= STAGES.index("execution") and not str(gates.get("blueprint", "")).startswith("approved"):
        out.append(f"$.gates.blueprint: stage {stage} needs the owner's blueprint approval")
    if stage == "done" and not str(item.get("result") or "").strip():
        out.append("$.result: a done item needs its eval evidence in result")
    return out


def check(obj, schema_name: str) -> list[str]:
    """Errors for one record against a named contract, including envelope payloads."""
    out = errors(obj, load_schema(schema_name))
    if schema_name == "roadmap_item" and isinstance(obj, dict):
        out += roadmap_rules(obj)
    if schema_name == "handoff_envelope" and isinstance(obj, dict):
        inner = obj.get("payload_schema")
        if inner and isinstance(obj.get("payload"), dict):
            if not (CONTRACTS / f"{inner}.schema.json").exists():
                out.append(f"$.payload_schema: no contract named {inner!r}")
            else:
                out += [e.replace("$", "$.payload", 1) for e in check(obj["payload"], inner)]
    return out


def _yaml_load(text: str, label: str):
    try:
        import yaml  # optional: only YAML and markdown inputs need it
    except ImportError as e:
        raise SystemExit(f"{label}: YAML input needs PyYAML (uv run --no-project --with pyyaml ...)") from e
    return yaml.safe_load(text)


def load_records(path: Path) -> list[tuple[str, object]]:
    """(label, parsed object) pairs; a parse failure comes back as (label, ParseError)."""
    text = path.read_text(encoding="utf-8")
    try:
        if path.suffix == ".jsonl":
            return [(f"{path.name}:{i + 1}", json.loads(line))
                    for i, line in enumerate(text.splitlines()) if line.strip()]
        if path.suffix == ".json":
            obj = json.loads(text)
        elif path.suffix in (".yaml", ".yml"):
            obj = _yaml_load(text, path.name)
        elif path.suffix == ".md":
            blocks = re.findall(r"```ya?ml\s*\n(.*?)```", text, re.S)
            if not blocks:
                return [(path.name, ParseError("no ```yaml block"))]
            obj = [x for b in blocks for x in (lambda v: v if isinstance(v, list) else [v])(_yaml_load(b, path.name))]
            obj = obj if len(obj) != 1 else obj[0]
        else:
            return [(path.name, ParseError(f"unsupported file type {path.suffix}"))]
    except (json.JSONDecodeError, ValueError) as e:
        return [(path.name, ParseError(str(e).splitlines()[0]))]
    except Exception as e:  # yaml.YAMLError without importing yaml at module level
        return [(path.name, ParseError(str(e).splitlines()[0]))]
    if isinstance(obj, list):
        return [(f"{path.name}[{i}]", o) for i, o in enumerate(obj)]
    return [(path.name, obj)]


class ParseError(str):
    pass


def validate_file(schema_name: str, path: Path) -> list[str]:
    problems: list[str] = []
    for label, obj in load_records(path):
        if isinstance(obj, ParseError):
            problems.append(f"{label}: cannot parse ({obj})")
            continue
        problems += [f"{label}: {err}" for err in check(obj, schema_name)]
    return problems


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    problems = []
    for p in argv[2:]:
        problems += validate_file(argv[1], Path(p))
    for line in problems:
        print(line)
    print("ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
