"""Allowlisted tools that agents may request."""

from __future__ import annotations

from .errors import AgentOutputError
from .knowledge import KnowledgeBase
from .models import SearchResult, ToolCall


class LocalToolRouter:
    """Execute only bounded search requests against the configured local notes."""

    def __init__(self, knowledge: KnowledgeBase, *, top_k: int = 4):
        if not 1 <= top_k <= 10:
            raise ValueError("top_k must be between 1 and 10.")
        self.knowledge = knowledge
        self.top_k = top_k

    def execute(self, call: ToolCall) -> tuple[SearchResult, ...]:
        if call.name != "search_knowledge":
            raise AgentOutputError(f"Tool '{call.name}' is not allowed; only local knowledge search is available.")
        query = call.query.strip()
        if not query or len(query) > 200:
            raise AgentOutputError("Knowledge search queries must contain 1 to 200 characters.")
        return self.knowledge.search(query, top_k=self.top_k)
