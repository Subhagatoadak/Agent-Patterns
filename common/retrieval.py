"""Lightweight, dependency-free keyword retriever shared by RAG-style
patterns.

Deliberately not a vector store: this benchmark measures how well a
pattern's retrieve-then-generate *architecture* performs (does grounding
the agent in retrieved context beat plain in-context recall or agent-driven
memory tool calls), not embedding quality. Scoring is plain keyword
overlap - the same deterministic, judge-free approach `common/tasks.py`
scorers use - so retrieval results are reproducible without an API call.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Document:
    id: str
    text: str


_WORD_RE = re.compile(r"\w+")


def _words(text: str) -> set[str]:
    return set(_WORD_RE.findall(text.lower()))


def retrieve(corpus: list[Document], query: str, k: int = 3) -> list[Document]:
    """Return the top-k documents by keyword overlap with `query`, most
    relevant first. Documents with zero overlap are excluded rather than
    padding the result with irrelevant context."""
    query_words = _words(query)
    scored = []
    for doc in corpus:
        overlap = len(query_words & _words(doc.text))
        if overlap > 0:
            scored.append((overlap, doc))
    scored.sort(key=lambda pair: -pair[0])
    return [doc for _, doc in scored[:k]]
