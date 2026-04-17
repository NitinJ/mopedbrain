import json
import pytest
from pathlib import Path
from unittest.mock import patch

@pytest.fixture
def brain_root(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "cats").mkdir()
    (raw / "cats" / "article.md").write_text("# Cats article")
    (raw / "uncat.md").write_text("# Uncategorized")
    return tmp_path

def test_load_manifest_returns_empty_when_missing(brain_root):
    from mopedbrain.manifest import load_manifest
    with patch("mopedbrain.manifest.MANIFEST_DIR", brain_root / ".mopedbrain"):
        result = load_manifest()
    assert result == {"ingested": []}

def test_get_pending_finds_all_raw_files(brain_root):
    from mopedbrain.manifest import get_pending
    with patch("mopedbrain.manifest.MANIFEST_DIR", brain_root / ".mopedbrain"):
        pending = get_pending(brain_root / "raw")
    paths = [str(p) for p in pending]
    assert any("article.md" in p for p in paths)
    assert any("uncat.md" in p for p in paths)

def test_mark_ingested_persists_entry(brain_root):
    from mopedbrain.manifest import mark_ingested, load_manifest
    manifest_dir = brain_root / ".mopedbrain"
    with patch("mopedbrain.manifest.MANIFEST_DIR", manifest_dir):
        mark_ingested("raw/cats/article.md", ["domestic-cats"], ["index"], "cats")
        manifest = load_manifest()
    assert len(manifest["ingested"]) == 1
    entry = manifest["ingested"][0]
    assert entry["path"] == "raw/cats/article.md"
    assert entry["pages_created"] == ["domestic-cats"]
    assert entry["topic_inferred"] == "cats"

def test_get_pending_excludes_ingested_files(brain_root):
    from mopedbrain.manifest import mark_ingested, get_pending
    manifest_dir = brain_root / ".mopedbrain"
    with patch("mopedbrain.manifest.MANIFEST_DIR", manifest_dir):
        mark_ingested("raw/cats/article.md", [], [], "cats")
        pending = get_pending(brain_root / "raw")
    paths = [str(p) for p in pending]
    assert not any("article.md" in p for p in paths)
    assert any("uncat.md" in p for p in paths)
