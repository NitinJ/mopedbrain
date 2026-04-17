import shutil
from pathlib import Path
import click
from mopedbrain.config import set_preference
from mopedbrain.manifest import get_pending
from mopedbrain.search import search as bm25_search

BRAIN_ROOT = Path("brain")


def _raw_dir() -> Path:
    return BRAIN_ROOT / "raw"

def _compiled_dir() -> Path:
    return BRAIN_ROOT / "compiled"

def _pages_dir() -> Path:
    return _compiled_dir() / "pages"

def _conflicts_path() -> Path:
    return _compiled_dir() / "conflicts.md"


@click.group()
def cli():
    """mopedbrain — maintain a wiki from raw knowledge."""


@cli.command()
def status():
    """Show pending files, wiki page count, and unresolved conflicts."""
    pending = get_pending(_raw_dir())
    pages = list(_pages_dir().glob("*.md")) if _pages_dir().exists() else []
    unresolved = 0
    if _conflicts_path().exists():
        unresolved = _conflicts_path().read_text().count("PENDING-USER")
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
    if show_pending:
        files = get_pending(_raw_dir())
        for f in files:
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
        files = get_pending(_raw_dir())
        if topic:
            files = [f for f in files if topic in str(f)]
        click.echo(f"Batch ingest: {len(files)} pending file(s)")
        for f in files:
            click.echo(f"  {f}")
        click.echo("Claude will process these in batch mode (no interactive prompts).")
        return
    click.echo("Usage: mopedbrain ingest <path> | --batch | --pending")


@cli.command()
@click.argument("query")
@click.option("--limit", default=10, show_default=True)
def search(query: str, limit: int) -> None:
    """BM25 search over wiki pages."""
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


@cli.group()
def config() -> None:
    """Manage wiki preferences."""


@config.command("set")
@click.argument("key")
@click.argument("value")
def config_set(key: str, value: str) -> None:
    """Set a dotted preference key."""
    set_preference(key, value)
    click.echo(f"Set {key} = {value}")
