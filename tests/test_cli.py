import pytest
from pathlib import Path
from click.testing import CliRunner
from unittest.mock import patch

@pytest.fixture
def brain(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "cats").mkdir()
    (raw / "cats" / "article.md").write_text("# Cats")
    pages = tmp_path / "compiled" / "pages"
    pages.mkdir(parents=True)
    (pages / "domestic-cats.md").write_text("# Domestic Cats\nCats are carnivores.")
    conflicts = tmp_path / "compiled" / "conflicts.md"
    conflicts.write_text("## conflict\nPENDING-USER\n")
    return tmp_path

def test_status_shows_pending_count(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    with patch("mopedbrain.cli.BRAIN_ROOT", brain), \
         patch("mopedbrain.manifest.MANIFEST_DIR", brain / ".mopedbrain"):
        result = runner.invoke(cli, ["status"])
    assert result.exit_code == 0
    assert "Pending files:" in result.output
    assert "1" in result.output

def test_search_returns_results(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    with patch("mopedbrain.cli.BRAIN_ROOT", brain):
        result = runner.invoke(cli, ["search", "carnivores"])
    assert result.exit_code == 0
    assert "domestic-cats" in result.output

def test_config_set_updates_preferences(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    prefs_path = brain / "wiki-preferences.yaml"
    with patch("mopedbrain.cli.BRAIN_ROOT", brain), \
         patch("mopedbrain.config.PREFS_PATH", prefs_path):
        result = runner.invoke(cli, ["config", "set", "formatting.tl_dr_length", "short"])
    assert result.exit_code == 0
    assert "short" in result.output

def test_ingest_pending_flag_lists_files(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    with patch("mopedbrain.cli.BRAIN_ROOT", brain), \
         patch("mopedbrain.manifest.MANIFEST_DIR", brain / ".mopedbrain"):
        result = runner.invoke(cli, ["ingest", "--pending"])
    assert result.exit_code == 0
    assert "article.md" in result.output
