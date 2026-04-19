import re
from pathlib import Path
from typing import NamedTuple
from rank_bm25 import BM25Okapi


class SearchResult(NamedTuple):
    path: Path
    score: float
    excerpt: str


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def _extract_excerpt(text: str, query_tokens: list[str], length: int = 200) -> str:
    lower = text.lower()
    for token in query_tokens:
        idx = lower.find(token)
        if idx != -1:
            start = max(0, idx - 60)
            end = min(len(text), idx + length)
            return "..." + text[start:end].strip() + "..."
    return text[:length].strip() + "..."


def search(
    query: str,
    pages_dir: Path | None = None,
    limit: int = 10,
) -> list[SearchResult]:
    if pages_dir is None:
        from mopedbrain.config import get_brain_dir
        pages_dir = get_brain_dir() / "compiled" / "pages"
    pages = sorted(pages_dir.glob("*.md"))
    if not pages:
        return []
    corpus = [p.read_text(errors="ignore") for p in pages]
    tokenized = [_tokenize(doc) for doc in corpus]
    bm25 = BM25Okapi(tokenized)
    query_tokens = _tokenize(query)
    scores = bm25.get_scores(query_tokens)
    ranked = sorted(zip(scores, pages, corpus), key=lambda x: x[0], reverse=True)
    query_set = set(query_tokens)
    return [
        SearchResult(path=path, score=round(float(score), 4), excerpt=_extract_excerpt(text, query_tokens))
        for score, path, text in ranked[:limit]
        if query_set & set(_tokenize(text))
    ]
