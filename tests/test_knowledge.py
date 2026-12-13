from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studycrew.errors import KnowledgeBaseError
from studycrew.knowledge import KnowledgeBase, tokenize


class KnowledgeTests(unittest.TestCase):
    def test_tokenize_keeps_unicode_terms_and_casefolds(self) -> None:
        self.assertEqual(tokenize("Agent RAG தமிழ் 42"), ["agent", "rag", "தமிழ்", "42"])

    def test_search_ranks_relevant_note_and_returns_line_citation(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "agents.md").write_text("# Agent tools\nAn AI agent uses tools to act toward a goal.\n", encoding="utf-8")
            (root / "retrieval.md").write_text("# Retrieval\nBM25 ranks text passages using term frequency.\n", encoding="utf-8")
            (root / "ignore.csv").write_text("this is not indexed", encoding="utf-8")
            knowledge = KnowledgeBase(root)
            results = knowledge.search("AI agent uses tools", top_k=2)
        self.assertEqual(results[0].path, "agents.md")
        self.assertTrue(results[0].source_id.startswith("S"))
        self.assertGreaterEqual(results[0].start_line, 1)
        self.assertIn("agent", results[0].text.casefold())

    def test_search_returns_no_false_hit_for_unmatched_terms(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "note.md").write_text("Ocean tides and the moon", encoding="utf-8")
            results = KnowledgeBase(folder).search("quantum entanglement")
        self.assertEqual(results, ())

    def test_empty_folder_and_invalid_search_bounds_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "image.png").write_bytes(b"not a note")
            with self.assertRaises(KnowledgeBaseError):
                KnowledgeBase(folder)
            Path(folder, "note.txt").write_text("some text", encoding="utf-8")
            knowledge = KnowledgeBase(folder)
            with self.assertRaises(ValueError):
                knowledge.search("text", top_k=0)


if __name__ == "__main__":
    unittest.main()
