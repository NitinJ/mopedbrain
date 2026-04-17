"""Smoke tests verifying the full package installs and CLI works end-to-end."""
import subprocess
import sys
import json
import os
from pathlib import Path
import tempfile


def test_cli_entry_point_exists():
    result = subprocess.run(["mopedbrain", "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "mopedbrain" in result.stdout


def test_cli_status_command():
    with tempfile.TemporaryDirectory() as tmp:
        # CLI uses BRAIN_ROOT = Path("brain"), so raw dir is brain/raw/
        raw = Path(tmp) / "brain" / "raw"
        raw.mkdir(parents=True)
        (raw / "test.md").write_text("# test")
        result = subprocess.run(
            ["mopedbrain", "status"],
            capture_output=True, text=True,
            cwd=tmp,
        )
        assert result.returncode == 0
        assert "Pending files:" in result.stdout


def test_mcp_server_importable():
    result = subprocess.run(
        [sys.executable, "-c", "from mopedbrain.mcp_server import mcp; print(mcp.name)"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0
    assert "mopedbrain" in result.stdout


def test_all_templates_exist():
    templates = Path(__file__).parent.parent / "templates"
    required = [
        "WIKI_CLAUDE.md",
        "index_template.md",
        "log_template.md",
        "conflicts_template.md",
        "preferences_template.yaml",
        "obsidian/appearance.json",
        "obsidian/mopedbrain.css",
    ]
    for name in required:
        assert (templates / name).exists(), f"Missing template: {name}"


def test_all_skills_exist():
    skills = Path(__file__).parent.parent / "skills"
    for name in ("ingest", "query", "lint", "init"):
        assert (skills / name / "SKILL.md").exists(), f"Missing skill: {name}"


def test_all_commands_exist():
    commands = Path(__file__).parent.parent / "commands"
    for name in ("ingest", "query", "lint", "init"):
        assert (commands / f"{name}.md").exists(), f"Missing command: {name}"


def test_plugin_json_valid():
    plugin = json.loads(
        (Path(__file__).parent.parent / "plugin.json").read_text()
    )
    assert plugin["name"] == "mopedbrain"
    assert "mcpServers" in plugin
    assert len(plugin["commands"]) == 4
