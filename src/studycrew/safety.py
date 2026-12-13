"""Small deterministic checks around model-generated citations and text."""

from __future__ import annotations

import re

from .models import SearchResult

CITATION_PATTERN = re.compile(r"\[(S\d+)\]")


def citation_ids(text: str) -> tuple[str, ...]:
    return tuple(dict.fromkeys(CITATION_PATTERN.findall(text)))


def invalid_citations(text: str, sources: tuple[SearchResult, ...]) -> tuple[str, ...]:
    allowed = {source.source_id for source in sources}
    return tuple(identifier for identifier in citation_ids(text) if identifier not in allowed)


def needs_citation(text: str, sources: tuple[SearchResult, ...]) -> bool:
    return bool(sources) and not citation_ids(text)
