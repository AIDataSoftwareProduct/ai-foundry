from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


DEFAULT_CONFIG_TOML = """\
[models]
default = "claude-opus-4-7"
cheap = "claude-haiku-4-5-20251001"

[limits]
max_agent_iters = 20
fetch_timeout_s = 10
brief_max_sources = 12

[web]
host = "127.0.0.1"
port = 8765
"""


@dataclass
class Models:
    default: str = "claude-opus-4-7"
    cheap: str = "claude-haiku-4-5-20251001"


@dataclass
class Limits:
    max_agent_iters: int = 20
    fetch_timeout_s: int = 10
    brief_max_sources: int = 12


@dataclass
class Web:
    host: str = "127.0.0.1"
    port: int = 8765


@dataclass
class Config:
    home: Path
    api_key: str
    models: Models = field(default_factory=Models)
    limits: Limits = field(default_factory=Limits)
    web: Web = field(default_factory=Web)

    @property
    def db_path(self) -> Path:
        return self.home / "harness.db"

    @property
    def runs_dir(self) -> Path:
        return self.home / "runs"

    @property
    def skills_dir(self) -> Path:
        return self.home / "skills"

    @property
    def config_path(self) -> Path:
        return self.home / "config.toml"


def _resolve_home() -> Path:
    override = os.environ.get("HARNESS_HOME")
    if override:
        return Path(override).expanduser().resolve()
    return Path.home() / ".harness"


def load_config(require_api_key: bool = True) -> Config:
    home = _resolve_home()
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if require_api_key and not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Export it before running the harness."
        )

    cfg = Config(home=home, api_key=api_key)
    cfg_file = home / "config.toml"
    if cfg_file.exists():
        with cfg_file.open("rb") as f:
            data = tomllib.load(f)
        m = data.get("models", {})
        cfg.models = Models(
            default=m.get("default", cfg.models.default),
            cheap=m.get("cheap", cfg.models.cheap),
        )
        lim = data.get("limits", {})
        cfg.limits = Limits(
            max_agent_iters=int(lim.get("max_agent_iters", cfg.limits.max_agent_iters)),
            fetch_timeout_s=int(lim.get("fetch_timeout_s", cfg.limits.fetch_timeout_s)),
            brief_max_sources=int(lim.get("brief_max_sources", cfg.limits.brief_max_sources)),
        )
        w = data.get("web", {})
        cfg.web = Web(
            host=w.get("host", cfg.web.host),
            port=int(w.get("port", cfg.web.port)),
        )
    return cfg


def ensure_home(cfg: Config) -> None:
    cfg.home.mkdir(parents=True, exist_ok=True)
    cfg.runs_dir.mkdir(exist_ok=True)
    cfg.skills_dir.mkdir(exist_ok=True)
    if not cfg.config_path.exists():
        cfg.config_path.write_text(DEFAULT_CONFIG_TOML, encoding="utf-8")
