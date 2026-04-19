import json
from pathlib import Path
from datetime import datetime, timezone
from mopedbrain.config import get_brain_dir

_MANIFEST_FILE = "manifest.json"
_SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf", ".html"}


def _manifest_dir() -> Path:
    return get_brain_dir() / ".mopedbrain"

def _manifest_path() -> Path:
    return _manifest_dir() / _MANIFEST_FILE


def load_manifest() -> dict:
    p = _manifest_path()
    if not p.exists():
        return {"ingested": []}
    return json.loads(p.read_text())


def save_manifest(data: dict) -> None:
    _manifest_dir().mkdir(parents=True, exist_ok=True)
    _manifest_path().write_text(json.dumps(data, indent=2))


def get_ingested_paths(manifest: dict) -> set[str]:
    return {entry["path"] for entry in manifest["ingested"]}


def get_pending(raw_dir: Path | None = None) -> list[Path]:
    if raw_dir is None:
        raw_dir = get_brain_dir() / "raw"
    manifest = load_manifest()
    ingested = get_ingested_paths(manifest)
    pending = []
    for f in sorted(raw_dir.rglob("*")):
        if f.is_file() and f.suffix.lower() in _SUPPORTED_EXTENSIONS:
            rel = str(f.relative_to(raw_dir.parent))
            if rel not in ingested:
                pending.append(f)
    return pending


def mark_ingested(
    path: str,
    pages_created: list[str],
    pages_updated: list[str],
    topic_inferred: str = "",
) -> None:
    manifest = load_manifest()
    manifest["ingested"].append(
        {
            "path": path,
            "ingested_at": datetime.now(timezone.utc).isoformat(),
            "pages_created": pages_created,
            "pages_updated": pages_updated,
            "topic_inferred": topic_inferred,
        }
    )
    save_manifest(manifest)
