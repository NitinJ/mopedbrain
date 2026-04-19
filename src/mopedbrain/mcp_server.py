from pathlib import Path
from mcp.server.fastmcp import FastMCP
from mopedbrain.config import load_preferences, set_preference, get_brain_dir
from mopedbrain.manifest import get_pending, mark_ingested
from mopedbrain.search import search as bm25_search

mcp = FastMCP("mopedbrain")


def _compiled_dir() -> Path:
    return get_brain_dir() / "compiled"

def _raw_dir() -> Path:
    return get_brain_dir() / "raw"

def _conflicts_path() -> Path:
    return _compiled_dir() / "conflicts.md"


@mcp.tool()
def search(query: str, limit: int = 10) -> list[dict]:
    """BM25 search over the wiki pages directory. Returns ranked pages with excerpts."""
    results = bm25_search(query, pages_dir=_compiled_dir() / "pages", limit=limit)
    return [{"path": str(r.path), "score": r.score, "excerpt": r.excerpt} for r in results]


@mcp.tool()
def get_pending_files() -> list[str]:
    """List files in raw/ not yet recorded in the ingest manifest."""
    return [str(p) for p in get_pending(_raw_dir())]


@mcp.tool()
def get_conflicts() -> str:
    """Return full contents of conflicts.md."""
    if not _conflicts_path().exists():
        return ""
    return _conflicts_path().read_text()


@mcp.tool()
def mark_ingested_file(
    path: str,
    pages_created: list[str],
    pages_updated: list[str],
    topic_inferred: str = "",
) -> str:
    """Record a file as ingested in the manifest."""
    mark_ingested(path, pages_created, pages_updated, topic_inferred)
    return f"Marked {path} as ingested. Created: {pages_created}. Updated: {pages_updated}."


@mcp.tool()
def get_preferences() -> dict:
    """Read wiki-preferences.yaml and return all preferences."""
    return load_preferences()


@mcp.tool()
def update_preferences(key: str, value: str) -> str:
    """Update a dotted preference key in wiki-preferences.yaml."""
    set_preference(key, value)
    return f"Updated {key} = {value}"


if __name__ == "__main__":
    mcp.run()
