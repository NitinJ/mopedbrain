"""Smoke tests verifying the full package installs and CLI works end-to-end."""
import subprocess
import sys
import json
import os
from pathlib import Path
import tempfile


_MOPEDBRAIN_BIN = str(Path(sys.executable).parent / "mopedbrain")


def test_cli_entry_point_exists():
    result = subprocess.run([_MOPEDBRAIN_BIN, "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "mopedbrain" in result.stdout


def test_cli_status_command():
    with tempfile.TemporaryDirectory() as tmp:
        config_dir = Path(tmp) / ".config" / "mopedbrain"
        config_dir.mkdir(parents=True)
        brain_dir = Path(tmp) / "brain"
        raw = brain_dir / "raw"
        raw.mkdir(parents=True)
        (raw / "test.md").write_text("# test")
        (config_dir / "config.yaml").write_text(f"brain_dir: {brain_dir}\n")
        env = {**os.environ, "HOME": tmp, "XDG_CONFIG_HOME": str(Path(tmp) / ".config")}
        result = subprocess.run(
            [_MOPEDBRAIN_BIN, "status"],
            capture_output=True, text=True,
            env=env,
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
    templates = Path(__file__).parent.parent / "src" / "mopedbrain" / "templates"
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
