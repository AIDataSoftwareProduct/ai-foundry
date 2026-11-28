#!/usr/bin/env python3
"""
AI Entity Extractor - Local System Scanner
Run via Claude Code. Windows-first. Outputs structured JSON.
"""

import os, json, subprocess, sys
from pathlib import Path
from datetime import datetime

HOME = Path.home()
OUTPUT = HOME / "ai_entities_scan.json"
entities = []

def add(name, etype, category, path=None, meta=None):
    entities.append({
        "name": name,
        "type": etype,
        "category": category,
        "path": str(path) if path else None,
        "meta": meta or {},
        "scanned_at": datetime.now().isoformat()
    })

print("=== AI ENTITY EXTRACTOR ===\n")

# 1. OLLAMA MODELS
print("[1] Scanning Ollama models...")
try:
    result = subprocess.run(["ollama", "list"], capture_output=True, text=True)
    for line in result.stdout.strip().split("\n")[1:]:
        parts = line.split()
        if parts:
            add(parts[0], "local_model", "ollama",
                meta={"size": parts[2] if len(parts) > 2 else "unknown"})
            print(f"  + {parts[0]}")
except FileNotFoundError:
    print("  Ollama not found in PATH")

# 2. PIP PACKAGES (AI-related)
print("\n[2] Scanning pip packages...")
AI_KEYWORDS = {
    "langchain", "langgraph", "langflow", "autogen", "openai",
    "anthropic", "ollama", "llama", "transformers", "torch",
    "tensorflow", "chromadb", "lancedb", "qdrant", "weaviate",
    "sentence-transformers", "tiktoken", "instructor", "pydantic-ai",
    "crewai", "phidata", "agno", "smolagents", "haystack",
    "llama-index", "llamaindex", "groq", "mistral", "cohere",
    "huggingface", "diffusers", "accelerate", "bitsandbytes",
    "unsloth", "axolotl", "litellm", "dspy", "guidance",
    "outlines", "txtai", "fastembed", "nomic", "browser-use",
    "playwright", "crawl4ai", "firecrawl", "kuzu", "rdflib"
}
try:
    result = subprocess.run(
        [sys.executable, "-m", "pip", "list", "--format=json"],
        capture_output=True, text=True
    )
    pkgs = json.loads(result.stdout)
    for pkg in pkgs:
        name_lower = pkg["name"].lower().replace("-", "").replace("_", "")
        if any(kw.replace("-","") in name_lower for kw in AI_KEYWORDS):
            add(pkg["name"], "sdk_package", "pip",
                meta={"version": pkg["version"]})
            print(f"  + {pkg['name']} {pkg['version']}")
except Exception as e:
    print(f"  Error: {e}")

# 3. CONDA ENVIRONMENTS
print("\n[3] Scanning conda environments...")
try:
    result = subprocess.run(
        ["conda", "env", "list", "--json"],
        capture_output=True, text=True
    )
    envs = json.loads(result.stdout).get("envs", [])
    for env in envs:
        add(Path(env).name, "environment", "conda", path=env)
        print(f"  + {Path(env).name}")
except FileNotFoundError:
    print("  Conda not found")

# 4. GIT REPOS (AI-related)
print("\n[4] Scanning git repos...")
SCAN_DIRS = [
    HOME / "Documents",
    HOME / "Projects",
    HOME / "Storage",
    HOME / "Desktop",
    Path("C:/dev"),
    Path("C:/projects"),
]
AI_REPO_KEYWORDS = {
    "ai", "llm", "agent", "gpt", "claude", "ollama", "langchain",
    "rag", "embed", "model", "ml", "nlp", "bot", "knowledge"
}
for base in SCAN_DIRS:
    if not base.exists():
        continue
    try:
        for p in base.rglob(".git"):
            repo = p.parent
            name_lower = repo.name.lower()
            if any(kw in name_lower for kw in AI_REPO_KEYWORDS):
                try:
                    commit = subprocess.run(
                        ["git", "-C", str(repo), "log", "-1", "--format=%s"],
                        capture_output=True, text=True
                    ).stdout.strip()
                except:
                    commit = "unknown"
                add(repo.name, "repository", "git", path=repo,
                    meta={"last_commit": commit})
                print(f"  + {repo.name}")
    except (PermissionError, OSError):
        continue

# 5. LOCAL MODEL FILES
print("\n[5] Scanning local model files (.gguf, .bin, .safetensors)...")
MODEL_PATHS = [
    HOME / ".ollama",
    HOME / ".cache" / "huggingface",
    HOME / "models",
    Path("C:/models"),
    HOME / "lmstudio" / "models",
    HOME / ".lmstudio",
]
MODEL_EXTS = {".gguf", ".bin", ".safetensors", ".pt", ".pth"}
for base in MODEL_PATHS:
    if not base.exists():
        continue
    try:
        for f in base.rglob("*"):
            try:
                if f.suffix in MODEL_EXTS and f.is_file() and f.stat().st_size > 100_000_000:
                    size_gb = f.stat().st_size / 1e9
                    add(f.stem, "local_model", "file",
                        path=f, meta={"size_gb": round(size_gb, 2), "format": f.suffix})
                    print(f"  + {f.name} ({size_gb:.1f}GB)")
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError):
        continue

# 6. CONFIG / ENV FILES
print("\n[6] Scanning .env and config files (names only, no contents)...")
CONFIG_NAMES = {".env", ".env.local", "config.yaml", "config.json",
                ".claude", "CLAUDE.md", ".cursorrules"}
for base in SCAN_DIRS:
    if not base.exists():
        continue
    for name in CONFIG_NAMES:
        try:
            for f in base.rglob(name):
                add(f.name, "config", "dotfile", path=f.parent)
                print(f"  + {f} (path logged, content not read)")
        except (PermissionError, OSError):
            continue

# 7. INSTALLED APPS (Windows)
print("\n[7] Scanning installed apps...")
AI_APPS = {
    "LM Studio", "Ollama", "AnythingLLM", "Jan", "GPT4All",
    "Langflow", "Flowise", "Cursor", "Windsurf", "Void",
    "Trae", "Warp", "Obsidian", "Claude"
}
PROGRAM_DIRS = [
    Path("C:/Program Files"),
    Path("C:/Program Files (x86)"),
    HOME / "AppData/Local/Programs",
    HOME / "AppData/Local",
]
for base in PROGRAM_DIRS:
    if not base.exists():
        continue
    for app in AI_APPS:
        try:
            matches = list(base.glob(f"*{app}*"))
            for m in matches:
                add(app, "application", "installed", path=m)
                print(f"  + {app} at {m}")
        except (PermissionError, OSError):
            continue

# 8. NPM GLOBAL PACKAGES
print("\n[8] Scanning npm global packages...")
AI_NPM = {"langchain", "openai", "anthropic", "ollama",
           "llamaindex", "vercel-ai"}
try:
    result = subprocess.run(
        ["npm", "list", "-g", "--depth=0", "--json"],
        capture_output=True, text=True, shell=True
    )
    pkgs = json.loads(result.stdout).get("dependencies", {})
    for name in pkgs:
        if any(kw in name.lower() for kw in AI_NPM):
            add(name, "sdk_package", "npm",
                meta={"version": pkgs[name].get("version", "?")})
            print(f"  + {name}")
except Exception as e:
    print(f"  npm not found or no globals ({e})")

# OUTPUT
print(f"\n=== DONE - {len(entities)} entities found ===")
with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(entities, f, indent=2)
print(f"Saved to: {OUTPUT}")

# Summary
from collections import Counter
cats = Counter(e["category"] for e in entities)
for cat, count in cats.most_common():
    print(f"  {cat}: {count}")
