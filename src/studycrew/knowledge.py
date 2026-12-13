"""Bounded, local-only retrieval from Markdown and text notes."""

from __future__ import annotations

import math
import unicodedata
from collections import Counter
from pathlib import Path

from .errors import KnowledgeBaseError
from .models import SearchResult

SUPPORTED_SUFFIXES = {".md", ".markdown", ".txt", ".rst"}


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    current: list[str] = []
    for character in text:
        category = unicodedata.category(character)
        if category[0] in {"L", "N"} or (category[0] == "M" and current):
            current.append(character)
        elif current:
            tokens.append("".join(current).casefold())
            current = []
    if current:
        tokens.append("".join(current).casefold())
    return tokens


def _split_chunks(text: str, chunk_chars: int) -> list[tuple[int, int, str]]:
    lines = text.splitlines()
    chunks: list[tuple[int, int, str]] = []
    start = 0
    buffer: list[str] = []
    size = 0
    for index, line in enumerate(lines, start=1):
        if buffer and size + len(line) + 1 > chunk_chars:
            chunks.append((start, index - 1, "\n".join(buffer).strip()))
            buffer, size = [], 0
        if not buffer:
            start = index
        buffer.append(line)
        size += len(line) + 1
    if buffer:
        chunks.append((start, len(lines), "\n".join(buffer).strip()))
    return [(first, last, body) for first, last, body in chunks if body]


class KnowledgeBase:
    """Index plain local notes; no file is executed and symlinks are ignored."""

    def __init__(self, root: str | Path, *, chunk_chars: int = 900, max_files: int = 500):
        self.root = Path(root).expanduser().resolve()
        if not self.root.is_dir():
            raise KnowledgeBaseError(f"Knowledge folder does not exist or is not a directory: {self.root}")
        if chunk_chars < 200 or max_files < 1:
            raise ValueError("chunk_chars must be at least 200 and max_files must be positive.")
        self.documents: list[tuple[str, int, int, str, list[str], Counter[str]]] = []
        files = sorted(path for path in self.root.rglob("*") if path.is_file() and path.suffix.casefold() in SUPPORTED_SUFFIXES)
        if len(files) > max_files:
            files = files[:max_files]
        for path in files:
            resolved = path.resolve()
            if not resolved.is_relative_to(self.root):
                continue
            try:
                if resolved.stat().st_size > 1_000_000:
                    continue
                text = resolved.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                continue
            relative = resolved.relative_to(self.root).as_posix()
            for start, end, body in _split_chunks(text, chunk_chars):
                tokens = tokenize(body)
                if tokens:
                    self.documents.append((relative, start, end, body, tokens, Counter(tokens)))
        if not self.documents:
            raise KnowledgeBaseError(f"No readable Markdown or text notes found in {self.root}.")

    def search(self, query: str, *, top_k: int = 4) -> tuple[SearchResult, ...]:
        if not 1 <= top_k <= 10:
            raise ValueError("top_k must be between 1 and 10.")
        query_terms = set(tokenize(query))
        if not query_terms:
            return ()
        count = len(self.documents)
        document_frequency = Counter(
            term for term in query_terms if any(term in frequencies for *_, frequencies in self.documents)
        )
        average_length = sum(len(tokens) for _, _, _, _, tokens, _ in self.documents) / count
        ranked: list[tuple[float, int, tuple[str, int, int, str, list[str], Counter[str]]]] = []
        for index, document in enumerate(self.documents):
            _, _, _, _, tokens, frequencies = document
            score = 0.0
            for term in query_terms:
                term_frequency = frequencies[term]
                if not term_frequency:
                    continue
                df = document_frequency[term]
                inverse = math.log(1 + (count - df + 0.5) / (df + 0.5))
                length_norm = 1.2 * (0.25 + 0.75 * len(tokens) / max(average_length, 1))
                score += inverse * (term_frequency * 2.2) / (term_frequency + length_norm)
            if score > 0:
                ranked.append((score, index, document))
        ranked.sort(key=lambda item: (-item[0], item[2][0], item[2][1]))
        return tuple(
            SearchResult(f"S{rank}", document[0], document[1], document[2], score, document[3])
            for rank, (score, _, document) in enumerate(ranked[:top_k], start=1)
        )
