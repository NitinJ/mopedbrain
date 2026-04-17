import pytest
from pathlib import Path

@pytest.fixture
def pages_dir(tmp_path):
    pages = tmp_path / "pages"
    pages.mkdir()
    (pages / "cats.md").write_text("# Cats\nCats are obligate carnivores. They sleep 12-16 hours per day.")
    (pages / "dogs.md").write_text("# Dogs\nDogs are social animals. They are pack hunters.")
    (pages / "circadian-rhythm.md").write_text("# Circadian Rhythm\nCircadian rhythms control sleep-wake cycles in mammals.")
    return pages

def test_search_returns_relevant_results(pages_dir):
    from mopedbrain.search import search
    results = search("cats sleep", pages_dir=pages_dir)
    assert len(results) > 0
    top = results[0]
    assert "cats" in str(top.path).lower()

def test_search_ranks_by_relevance(pages_dir):
    from mopedbrain.search import search
    results = search("sleep cycles mammals", pages_dir=pages_dir)
    names = [r.path.stem for r in results]
    assert names[0] in ("cats", "circadian-rhythm")

def test_search_returns_excerpt(pages_dir):
    from mopedbrain.search import search
    results = search("obligate carnivores", pages_dir=pages_dir)
    assert len(results) > 0
    assert "carnivore" in results[0].excerpt.lower()

def test_search_empty_dir_returns_empty(tmp_path):
    from mopedbrain.search import search
    empty = tmp_path / "pages"
    empty.mkdir()
    results = search("anything", pages_dir=empty)
    assert results == []

def test_search_limit_respected(pages_dir):
    from mopedbrain.search import search
    results = search("the", pages_dir=pages_dir, limit=1)
    assert len(results) <= 1
