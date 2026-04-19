import shutil
from importlib.resources import files
from pathlib import Path
import click
from mopedbrain.config import get_brain_dir, set_brain_dir, set_preference, get_preference


def _raw_dir() -> Path:
    return get_brain_dir() / "raw"

def _compiled_dir() -> Path:
    return get_brain_dir() / "compiled"

def _pages_dir() -> Path:
    return _compiled_dir() / "pages"

def _conflicts_path() -> Path:
    return _compiled_dir() / "conflicts.md"

def _get_templates_dir() -> Path:
    return Path(str(files("mopedbrain").joinpath("templates")))


@click.group()
def cli():
    """mopedbrain — maintain a wiki from raw knowledge."""


@cli.command()
def status():
    """Show brain dir, pending files, wiki page count, and unresolved conflicts."""
    from mopedbrain.manifest import get_pending
    brain_dir = get_brain_dir()
    pending = get_pending(_raw_dir())
    pages = list(_pages_dir().glob("*.md")) if _pages_dir().exists() else []
    unresolved = 0
    if _conflicts_path().exists():
        unresolved = _conflicts_path().read_text().count("PENDING-USER")
    click.echo(f"Brain directory:      {brain_dir}")
    click.echo(f"Pending files:        {len(pending)}")
    click.echo(f"Wiki pages:           {len(pages)}")
    click.echo(f"Unresolved conflicts: {unresolved}")
    if pending:
        click.echo("\nPending:")
        for p in pending:
            click.echo(f"  {p}")


@cli.command()
@click.argument("path", required=False)
@click.option("--batch", is_flag=True)
@click.option("--pending", "show_pending", is_flag=True)
@click.option("--topic", default="")
def ingest(path: str | None, batch: bool, show_pending: bool, topic: str) -> None:
    """Ingest a source file or list pending files."""
    from mopedbrain.manifest import get_pending
    if show_pending:
        files_list = get_pending(_raw_dir())
        for f in files_list:
            click.echo(str(f))
        return
    if path:
        src = Path(path).expanduser().resolve()
        if not src.exists():
            raise click.ClickException(f"Path not found: {path}")
        if str(src).startswith(str(_raw_dir().resolve())):
            click.echo(f"Already in raw/: {src}")
        else:
            dest = _raw_dir() / src.name
            _raw_dir().mkdir(parents=True, exist_ok=True)
            if src.is_dir():
                shutil.copytree(src, dest, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dest)
            click.echo(f"Copied to {dest}")
        click.echo("Run /mopedbrain:ingest in Claude to process interactively.")
        return
    if batch:
        files_list = get_pending(_raw_dir())
        if topic:
            files_list = [f for f in files_list if topic in str(f)]
        click.echo(f"Batch ingest: {len(files_list)} pending file(s)")
        for f in files_list:
            click.echo(f"  {f}")
        click.echo("Claude will process these in batch mode (no interactive prompts).")
        return
    click.echo("Usage: mopedbrain ingest <path> | --batch | --pending")


@cli.command()
@click.argument("query")
@click.option("--limit", default=10, show_default=True)
def search(query: str, limit: int) -> None:
    """BM25 search over wiki pages."""
    from mopedbrain.search import search as bm25_search
    results = bm25_search(query, pages_dir=_pages_dir(), limit=limit)
    if not results:
        click.echo("No results.")
        return
    for r in results:
        click.echo(f"\n[{r.score:.4f}] {r.path.stem}")
        click.echo(f"  {r.excerpt}")


@cli.command()
def lint() -> None:
    """Prompt to run lint in Claude."""
    click.echo("Run /mopedbrain:lint in Claude to start a full lint pass.")


@cli.command()
@click.option("--resolved", "status_filter", flag_value="resolved")
@click.option("--pending", "status_filter", flag_value="pending", default=True)
def conflicts(status_filter: str) -> None:
    """Show conflict entries from conflicts.md."""
    p = _conflicts_path()
    if not p.exists():
        click.echo("No conflicts file found.")
        return
    text = p.read_text()
    marker = "RESOLVED" if status_filter == "resolved" else "PENDING-USER"
    blocks = [b for b in text.split("##") if marker in b and b.strip()]
    if not blocks:
        click.echo(f"No {status_filter} conflicts.")
        return
    click.echo(f"{len(blocks)} {status_filter} conflict(s):\n")
    for block in blocks:
        click.echo("##" + block[:400])
        click.echo("---")


@cli.command("templates-dir")
def templates_dir() -> None:
    """Print path to bundled templates directory."""
    click.echo(str(_get_templates_dir()))


@cli.group()
def config() -> None:
    """Manage mopedbrain configuration."""


@config.command("set")
@click.argument("key")
@click.argument("value")
def config_set(key: str, value: str) -> None:
    """Set a dotted wiki preference key."""
    set_preference(key, value)
    click.echo(f"Set {key} = {value}")


@config.command("get")
@click.argument("key")
def config_get(key: str) -> None:
    """Get a configuration value. Use 'brain_dir' for the brain directory."""
    if key == "brain_dir":
        click.echo(str(get_brain_dir()))
    else:
        val = get_preference(key)
        click.echo(str(val) if val is not None else "")


@config.command("set-brain-dir")
@click.argument("path")
def config_set_brain_dir(path: str) -> None:
    """Set the brain base directory (stored in ~/.config/mopedbrain/config.yaml)."""
    set_brain_dir(path)
    click.echo(f"Brain directory set to: {Path(path).expanduser().resolve()}")
