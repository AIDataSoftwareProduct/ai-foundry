from __future__ import annotations

import sys
import typer

from .config import Config, ensure_home, load_config
from .store import Store


app = typer.Typer(help="Personal agent harness for research and knowledge work.", no_args_is_help=True)


def _open() -> tuple[Config, Store]:
    cfg = load_config(require_api_key=False)
    ensure_home(cfg)
    return cfg, Store(cfg.db_path)


@app.command()
def init() -> None:
    """Create ~/.harness/, default config, and initialize the SQLite store."""
    cfg = load_config(require_api_key=False)
    ensure_home(cfg)
    Store(cfg.db_path).close()
    typer.echo(f"Initialized harness home at {cfg.home}")
    typer.echo(f"  config: {cfg.config_path}")
    typer.echo(f"  db:     {cfg.db_path}")
    typer.echo(f"  runs:   {cfg.runs_dir}")
    typer.echo(f"  skills: {cfg.skills_dir}")
    if not cfg.api_key:
        typer.secho("warn: ANTHROPIC_API_KEY is not set in env", fg=typer.colors.YELLOW)


@app.command("runs")
def list_runs(limit: int = typer.Option(20, "--limit", "-n")) -> None:
    """List recent runs."""
    _, store = _open()
    rows = store.list_runs(limit=limit)
    if not rows:
        typer.echo("no runs yet — try: harness run \"<your question>\"")
        return
    for r in rows:
        ts = r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else "?"
        typer.echo(f"{r.id}  {r.status:<7}  {ts}  {r.goal[:80]}")


@app.command()
def show(run_id: str) -> None:
    """Show a run's brief, steps, and token usage."""
    cfg, store = _open()
    run = store.get_run(run_id)
    if not run:
        typer.secho(f"no run with id {run_id}", fg=typer.colors.RED)
        raise typer.Exit(code=1)
    typer.echo(f"id:      {run.id}")
    typer.echo(f"goal:    {run.goal}")
    typer.echo(f"status:  {run.status}")
    typer.echo(f"tokens:  in={run.total_input_tokens} out={run.total_output_tokens} cache_read={run.total_cache_read}")
    if run.error:
        typer.secho(f"error:   {run.error}", fg=typer.colors.RED)
    steps = store.list_steps(run.id)
    if steps:
        typer.echo("steps:")
        for s in steps:
            typer.echo(f"  [{s.idx}] {s.kind:<11} {s.summary or ''}")
    if run.brief_path:
        brief_full = cfg.runs_dir / run.id / run.brief_path
        if brief_full.exists():
            typer.echo("\n--- brief ---")
            typer.echo(brief_full.read_text(encoding="utf-8"))


@app.command()
def run(goal: str, skill: str = typer.Option("research_brief", "--skill", "-s")) -> None:
    """Kick off a research run. (Wired in step 3.)"""
    typer.secho("`harness run` is wired in step 3 — coming next.", fg=typer.colors.YELLOW)
    raise typer.Exit(code=2)


@app.command()
def ask(run_id: str, question: str) -> None:
    """Ask a follow-up against an existing run. (Wired in step 3.)"""
    typer.secho("`harness ask` is wired in step 3 — coming next.", fg=typer.colors.YELLOW)
    raise typer.Exit(code=2)


@app.command()
def web(host: str = typer.Option(None), port: int = typer.Option(None)) -> None:
    """Start the local web dashboard. (Wired in step 4.)"""
    typer.secho("`harness web` is wired in step 4 — coming next.", fg=typer.colors.YELLOW)
    raise typer.Exit(code=2)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
