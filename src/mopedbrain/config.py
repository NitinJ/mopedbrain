from pathlib import Path
from typing import Any
import yaml

PREFS_PATH = Path("brain/wiki-preferences.yaml")

DEFAULT_PREFERENCES = {
    "presentation": {
        "theme": "minimal",
        "font_body": "iA Writer Quattro",
        "font_heading": "Inter",
    },
    "formatting": {
        "mermaid_diagrams": "auto",
        "max_paragraph_lines": 5,
        "tl_dr_length": "medium",
        "prefer_tables": True,
    },
    "pages": {
        "entity_style": "standard",
        "show_open_questions": True,
        "show_connections_section": True,
    },
    "callouts": {
        "contradiction_style": "warning",
        "show_confidence_badge": True,
    },
}


def load_preferences() -> dict:
    if not PREFS_PATH.exists():
        return {}
    return yaml.safe_load(PREFS_PATH.read_text()) or {}


def save_preferences(prefs: dict) -> None:
    PREFS_PATH.write_text(
        yaml.dump(prefs, default_flow_style=False, allow_unicode=True)
    )


def write_default_preferences() -> None:
    save_preferences(DEFAULT_PREFERENCES)


def get_preference(key: str) -> Any:
    prefs = load_preferences()
    val: Any = prefs
    for part in key.split("."):
        if not isinstance(val, dict):
            return None
        val = val.get(part)
    return val


def set_preference(key: str, value: Any) -> None:
    prefs = load_preferences()
    parts = key.split(".")
    d = prefs
    for part in parts[:-1]:
        d = d.setdefault(part, {})
    d[parts[-1]] = value
    save_preferences(prefs)
