"""Generate harness wrappers from one agent definition (BLD-001).

Source of truth:  agents/<name>/AGENT.md   (YAML-ish frontmatter + markdown body)
Generated:        .claude/agents/<name>.md  (Claude Code subagent)
                  .codex/agents/<name>.toml (Codex agent)
Never edit the generated files; edit AGENT.md and re-run:
    python Software-Factory/agent-tools/gen_wrappers.py            # all agents
    python Software-Factory/agent-tools/gen_wrappers.py --check    # exit 1 if any wrapper is stale
Stdlib only.
"""
from __future__ import annotations
import sys
from pathlib import Path

FACTORY = Path(__file__).resolve().parents[2]  # Factory/Software-Factory/agent-tools/this.py
REPO = FACTORY / "Agent-Factory"
BANNER = "GENERATED from Agent-Factory/agents/{name}/AGENT.md by Software-Factory/agent-tools/gen_wrappers.py. Do not edit."


def parse(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{path}: missing frontmatter")
    _, fm, body = text.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"')
    return meta, body.strip() + "\n"


def toml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(meta: dict[str, str], body: str) -> dict[Path, str]:
    name = meta["name"]
    banner = BANNER.format(name=name)
    claude = ["---", f"name: {name}", f"description: {meta['description']}"]
    if meta.get("tools"): claude.append(f"tools: {meta['tools']}")
    if meta.get("model"): claude.append(f"model: {meta['model']}")
    claude += ["---", "", f"<!-- {banner} -->", "", body]
    codex = [f"# {banner}", f"name = {toml_str(name)}", f"description = {toml_str(meta['description'])}"]
    if meta.get("codex_model"): codex.append(f"model = {toml_str(meta['codex_model'])}")
    codex.append("developer_instructions = '''\n" + body.replace("'''", "' ' '") + "'''")
    return {
        REPO / ".claude" / "agents" / f"{name}.md": "\n".join(claude),
        REPO / ".codex" / "agents" / f"{name}.toml": "\n".join(codex) + "\n",
        FACTORY / ".claude" / "agents" / f"{name}.md": "\n".join(claude),
        FACTORY / ".codex" / "agents" / f"{name}.toml": "\n".join(codex) + "\n",
    }


def main() -> int:
    check = "--check" in sys.argv
    stale = 0
    for agent_md in sorted((REPO / "agents").glob("*/AGENT.md")):
        for out, content in render(*parse(agent_md)).items():
            current = out.read_text(encoding="utf-8") if out.exists() else None
            if current == content:
                continue
            stale += 1
            if check:
                print("STALE", out.relative_to(FACTORY))
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(content, encoding="utf-8", newline="\n")
                print("wrote", out.relative_to(FACTORY))
    if check and stale:
        return 1
    print("up to date" if not stale else f"{stale} file(s) {'stale' if check else 'written'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
