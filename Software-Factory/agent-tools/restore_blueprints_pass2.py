"""One-off pass 2: compound-word leftovers, filenames, and honest status fields."""
import re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2] / "Agent-Factory"
ROOTS = [REPO / "blueprints", REPO / "context" / "decisions-v1", REPO / "OWNER_PROFILE.md"]
RULES = [
    (r"(?i)monarch", "owner"), (r"Kingdom", "System"), (r"kingdom", "system"),
    (r"Founding_Court", "Core_Team"), (r"_Court\b", "_Team"), (r"court_or_pod", "team_or_pod"),
    (r"KC2", "ARCH"), (r"kc2", "architect"), (r"(?<![A-Za-z])ARK(?=[-_])", "BUILDER"), (r"(?<![A-Za-z])Dex(?=[-_])", "librarian"),
    (r"^role: Mind$", "role: Planner"), (r"^role: Keeper$", "role: Knowledge"), (r"^role: Maker$", "role: Builder"), (r"^role: Senses$", "role: Observability"),
    (r"^status: active-pilot$", "status: blueprint  # v1 said active-pilot; never ran as an agent"),
    (r"^status: active$", "status: blueprint  # v1 said active; never ran as an agent"),
]
C = [(re.compile(p, re.M), r) for p, r in RULES]
total = 0
files = [f for root in ROOTS for f in ([root] if root.is_file() else root.rglob("*")) if f.is_file()]
for f in files:
    if f.suffix.lower() in {".md", ".yaml", ".yml", ".json", ".jsonl"}:
        s = f.read_text(encoding="utf-8"); o = s
        for rx, rep in C: s = rx.sub(rep, s)
        if s != o: f.write_text(s, encoding="utf-8"); total += 1
# rename files whose names still carry old names
for f in sorted(files, key=lambda p: -len(str(p))):
    n = f.name
    n2 = n.replace("ARK-PATCH-KC2", "BUILDER-PATCH-ARCH").replace("ARK-RUN", "BUILDER-RUN").replace("ARK-EVAL", "BUILDER-EVAL").replace("kc2", "architect").replace("KC2", "ARCH").replace("ark_", "builder_").replace("dex_", "").replace("reknight", "rebuild")
    if n2 != n and f.exists():
        f.rename(f.with_name(n2)); print("renamed", f.relative_to(REPO), "->", n2)
print("files edited:", total)
