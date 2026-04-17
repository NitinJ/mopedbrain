import pytest
from pathlib import Path
from unittest.mock import patch

@pytest.fixture
def prefs_path(tmp_path):
    return tmp_path / "wiki-preferences.yaml"

def test_load_preferences_returns_empty_when_missing(prefs_path):
    from mopedbrain.config import load_preferences
    with patch("mopedbrain.config.PREFS_PATH", prefs_path):
        result = load_preferences()
    assert result == {}

def test_set_and_get_simple_key(prefs_path):
    from mopedbrain.config import set_preference, get_preference
    with patch("mopedbrain.config.PREFS_PATH", prefs_path):
        set_preference("formatting.tl_dr_length", "short")
        value = get_preference("formatting.tl_dr_length")
    assert value == "short"

def test_set_nested_key_does_not_clobber_siblings(prefs_path):
    from mopedbrain.config import set_preference, get_preference
    with patch("mopedbrain.config.PREFS_PATH", prefs_path):
        set_preference("formatting.tl_dr_length", "short")
        set_preference("formatting.prefer_tables", True)
        assert get_preference("formatting.tl_dr_length") == "short"
        assert get_preference("formatting.prefer_tables") is True

def test_get_missing_key_returns_none(prefs_path):
    from mopedbrain.config import get_preference
    with patch("mopedbrain.config.PREFS_PATH", prefs_path):
        assert get_preference("nonexistent.key") is None
