from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from studycrew.agents import PlannerAgent
from studycrew.errors import AgentOutputError
from studycrew.knowledge import KnowledgeBase
from studycrew.models import SearchResult
from studycrew.providers import DemoChatProvider
from studycrew.safety import citation_ids, invalid_citations, needs_citation
from studycrew.tools import LocalToolRouter


class StaticProvider:
    def __init__(self, content: str):
        self.content = content

    def chat(self, system: str, user: str, *, json_mode: bool = False) -> str:
        return self.content


class AgentToolSafetyTests(unittest.TestCase):
    def test_planner_accepts_only_allowlisted_tool_calls(self) -> None:
        provider = StaticProvider(json.dumps({
            "summary": "Learn agents",
            "steps": ["Read", "Explain"],
            "tool_calls": [
                {"name": "search_knowledge", "arguments": {"query": "agent tools"}},
                {"name": "run_shell", "arguments": {"query": "delete files"}},
            ],
        }))
        plan = PlannerAgent(provider).plan("agent tools", "explain")
        self.assertEqual(plan.steps, ("Read", "Explain"))
        self.assertEqual(len(plan.tool_calls), 1)
        self.assertEqual(plan.tool_calls[0].name, "search_knowledge")

    def test_planner_falls_back_when_model_json_is_malformed(self) -> None:
        plan = PlannerAgent(StaticProvider("not json")).plan("RAG", "explain")
        self.assertIn("RAG", plan.summary)
        self.assertEqual(plan.tool_calls[0].query, "RAG")

    def test_tool_router_rejects_unknown_tool_and_blank_query(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "note.md").write_text("AI agent uses tools", encoding="utf-8")
            router = LocalToolRouter(KnowledgeBase(folder))
            from studycrew.models import ToolCall
            with self.assertRaises(AgentOutputError):
                router.execute(ToolCall("shell", "anything"))
            with self.assertRaises(AgentOutputError):
                router.execute(ToolCall("search_knowledge", "  "))

    def test_citation_helpers_check_current_source_ids(self) -> None:
        source = SearchResult("S1", "note.md", 1, 2, 0.5, "AI agents use tools")
        self.assertEqual(citation_ids("A note [S1] and [S1]."), ("S1",))
        self.assertEqual(invalid_citations("A note [S1] [S9].", (source,)), ("S9",))
        self.assertTrue(needs_citation("An answer without refs", (source,)))
        self.assertFalse(needs_citation("A note [S1]", (source,)))

    def test_demo_provider_identifies_itself_as_deterministic(self) -> None:
        self.assertIn("test double", DemoChatProvider.__doc__ or "")


if __name__ == "__main__":
    unittest.main()
