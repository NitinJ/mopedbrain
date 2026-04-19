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


def _patch_brain(brain):
    """Patch get_brain_dir in all modules that imported it."""
    return (
        patch("mopedbrain.cli.get_brain_dir", return_value=brain),
        patch("mopedbrain.manifest.get_brain_dir", return_value=brain),
        patch("mopedbrain.config.get_brain_dir", return_value=brain),
    )


def test_status_shows_pending_count(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    p1, p2, p3 = _patch_brain(brain)
    with p1, p2, p3:
        result = runner.invoke(cli, ["status"])
    assert result.exit_code == 0
    assert "Pending files:" in result.output
    assert "1" in result.output


def test_search_returns_results(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    p1, p2, p3 = _patch_brain(brain)
    with p1, p2, p3:
        result = runner.invoke(cli, ["search", "carnivores"])
    assert result.exit_code == 0
    assert "domestic-cats" in result.output


def test_config_set_updates_preferences(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    p1, p2, p3 = _patch_brain(brain)
    with p1, p2, p3:
        result = runner.invoke(cli, ["config", "set", "formatting.tl_dr_length", "short"])
    assert result.exit_code == 0
    assert "short" in result.output


def test_ingest_pending_flag_lists_files(brain):
    from mopedbrain.cli import cli
    runner = CliRunner()
    p1, p2, p3 = _patch_brain(brain)
    with p1, p2, p3:
        result = runner.invoke(cli, ["ingest", "--pending"])
    assert result.exit_code == 0
    assert "article.md" in result.output
