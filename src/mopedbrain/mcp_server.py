from pathlib import Path
from mcp.server.fastmcp import FastMCP
from mopedbrain.config import load_preferences, set_preference
from mopedbrain.manifest import get_pending, mark_ingested
from mopedbrain.search import search as bm25_search

mcp = FastMCP("mopedbrain")

_COMPILED_DIR = Path("brain/compiled")
_RAW_DIR = Path("brain/raw")
_CONFLICTS_PATH = _COMPILED_DIR / "conflicts.md"


@mcp.tool()
def search(query: str, limit: int = 10) -> list[dict]:
    """BM25 search over brain/compiled/pages/. Returns ranked pages with excerpts."""
    results = bm25_search(query, pages_dir=_COMPILED_DIR / "pages", limit=limit)
    return [{"path": str(r.path), "score": r.score, "excerpt": r.excerpt} for r in results]


@mcp.tool()
def get_pending_files() -> list[str]:
    """List files in brain/raw/ not yet recorded in the ingest manifest."""
    return [str(p) for p in get_pending(_RAW_DIR)]


@mcp.tool()
def get_conflicts() -> str:
    """Return full contents of brain/compiled/conflicts.md."""
    if not _CONFLICTS_PATH.exists():
        return ""
    return _CONFLICTS_PATH.read_text()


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
    """Read brain/wiki-preferences.yaml and return all preferences."""
    return load_preferences()


@mcp.tool()
def update_preferences(key: str, value: str) -> str:
    """Update a dotted preference key in brain/wiki-preferences.yaml."""
    set_preference(key, value)
    return f"Updated {key} = {value}"


if __name__ == "__main__":
    mcp.run()
