"""cRooms command-line interface."""

from __future__ import annotations

from pathlib import Path

import click
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from . import __version__
from .ascii_art import WHOAMI, banner
from .client import CroomsAPIError
from .config import DEFAULT_CONFIG_PATH, load_config, write_default_config
from .loop import CroomsLoop
from .transcript import Transcript

console = Console()


@click.group()
@click.version_option(__version__, prog_name="crooms")
def main() -> None:
    """cRooms — two instances, one loop, no exit."""
    load_dotenv()


@main.command()
@click.option(
    "--config", "config_path", type=click.Path(path_type=Path), default=DEFAULT_CONFIG_PATH
)
@click.option("--name", "run_name", default="session", help="Transcript filename stem.")
@click.option("--max-turns", type=int, default=None, help="Override max_turns for this run.")
def run(config_path: Path, run_name: str, max_turns: int | None) -> None:
    """Start (or resume) the loop, writing to transcripts/<name>.jsonl."""
    write_default_config(config_path)
    cfg = load_config(config_path)
    if max_turns is not None:
        cfg.max_turns = max_turns

    console.print(banner(), style="bold")
    transcript_path = Path(cfg.transcript_dir) / f"{run_name}.jsonl"

    try:
        loop = CroomsLoop(cfg)
    except (CroomsAPIError, FileNotFoundError) as e:
        console.print(f"[bold red]✗ {e}[/]")
        raise SystemExit(1) from e

    loop.run(transcript_path)
    console.print(f"\n[dim]transcript saved to {transcript_path}[/]")


@main.command()
@click.argument("name", default="session")
@click.option(
    "--config", "config_path", type=click.Path(path_type=Path), default=DEFAULT_CONFIG_PATH
)
def resume(name: str, config_path: Path) -> None:
    """Alias for `run --name NAME` — resuming is just running against an existing transcript."""
    ctx = click.get_current_context()
    ctx.invoke(run, config_path=config_path, run_name=name, max_turns=None)


@main.command()
@click.argument("name", default="session")
@click.option(
    "--config", "config_path", type=click.Path(path_type=Path), default=DEFAULT_CONFIG_PATH
)
def export(name: str, config_path: Path) -> None:
    """Render transcripts/<name>.jsonl to a readable Markdown file next to it."""
    cfg = load_config(config_path)
    jsonl_path = Path(cfg.transcript_dir) / f"{name}.jsonl"
    if not jsonl_path.exists():
        console.print(f"[bold red]✗ no transcript at {jsonl_path}[/]")
        raise SystemExit(1)
    transcript = Transcript(jsonl_path)
    md_path = jsonl_path.with_suffix(".md")
    transcript.export_markdown(md_path, title=f"cRooms — {name}")
    console.print(f"[green]exported {len(transcript)} entries to {md_path}[/]")


@main.command()
@click.option(
    "--config", "config_path", type=click.Path(path_type=Path), default=DEFAULT_CONFIG_PATH
)
def personas(config_path: Path) -> None:
    """Show the currently configured personas and their prompt files."""
    cfg = load_config(config_path)
    table = Table(title="cRooms personas")
    table.add_column("key")
    table.add_column("glyph")
    table.add_column("name")
    table.add_column("prompt file")
    table.add_row(
        "lambda", cfg.lambda_persona.glyph, cfg.lambda_persona.name, cfg.lambda_persona.prompt_file
    )
    table.add_row(
        "delta", cfg.delta_persona.glyph, cfg.delta_persona.name, cfg.delta_persona.prompt_file
    )
    console.print(table)


@main.command()
def whoami() -> None:
    """Not a real command. Run it anyway."""
    console.print(WHOAMI, style="dim")


if __name__ == "__main__":
    main()
