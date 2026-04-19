import pytest
from pathlib import Path
from unittest.mock import patch


@pytest.fixture
def brain(tmp_path):
    return tmp_path


def test_load_preferences_returns_empty_when_missing(brain):
    from mopedbrain.config import load_preferences
    with patch("mopedbrain.config.get_brain_dir", return_value=brain):
        result = load_preferences()
    assert result == {}


def test_set_and_get_simple_key(brain):
    from mopedbrain.config import set_preference, get_preference
    with patch("mopedbrain.config.get_brain_dir", return_value=brain):
        set_preference("formatting.tl_dr_length", "short")
        value = get_preference("formatting.tl_dr_length")
    assert value == "short"


def test_set_nested_key_does_not_clobber_siblings(brain):
    from mopedbrain.config import set_preference, get_preference
    with patch("mopedbrain.config.get_brain_dir", return_value=brain):
        set_preference("formatting.tl_dr_length", "short")
        set_preference("formatting.prefer_tables", True)
        assert get_preference("formatting.tl_dr_length") == "short"
        assert get_preference("formatting.prefer_tables") is True


def test_get_missing_key_returns_none(brain):
    from mopedbrain.config import get_preference
    with patch("mopedbrain.config.get_brain_dir", return_value=brain):
        assert get_preference("nonexistent.key") is None
