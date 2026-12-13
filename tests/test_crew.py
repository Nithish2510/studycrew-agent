from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studycrew.crew import StudyCrew
from studycrew.knowledge import KnowledgeBase
from studycrew.providers import DemoChatProvider


class RevisionProvider:
    def __init__(self):
        self.demo = DemoChatProvider()

    def chat(self, system: str, user: str, *, json_mode: bool = False) -> str:
        role = system.splitlines()[0].casefold()
        if "role: tutor" in role:
            return "This answer refers to a source that was not retrieved [S99]."
        if "role: reviser" in role:
            return "## Corrected\n\nThe notes explain the agent loop. [S1]"
        return self.demo.chat(system, user, json_mode=json_mode)


class CrewTests(unittest.TestCase):
    def knowledge(self, folder: str) -> KnowledgeBase:
        notes = Path(folder) / "notes"
        notes.mkdir()
        (notes / "agents.md").write_text(
            "# Agents\nAn AI agent plans a goal, uses an allowed tool, reads the result, and checks its next step.\n",
            encoding="utf-8",
        )
        return KnowledgeBase(notes)

    def test_explain_mode_runs_complete_agent_trace_with_citation(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            result = StudyCrew(self.knowledge(folder), DemoChatProvider()).run("AI agent tool use")
        self.assertEqual(result.mode, "explain")
        self.assertTrue(result.review.approved)
        self.assertIn("[S1]", result.answer)
        self.assertTrue(any(event.agent == "Planner" for event in result.events))
        self.assertTrue(any(event.action == "search_knowledge" for event in result.events))
        self.assertTrue(any(event.agent == "Reviewer" for event in result.events))

    def test_quiz_and_plan_modes_route_to_expected_output(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            knowledge = self.knowledge(folder)
            quiz = StudyCrew(knowledge, DemoChatProvider()).run("AI agents", mode="quiz")
            plan = StudyCrew(knowledge, DemoChatProvider()).run("AI agents", mode="plan")
        self.assertIn("Quick quiz", quiz.answer)
        self.assertTrue(any(event.agent == "Quizmaster" for event in quiz.events))
        self.assertIn("Study plan", plan.answer)

    def test_review_rejects_bad_citation_then_reviser_fixes_once(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            result = StudyCrew(self.knowledge(folder), RevisionProvider()).run("AI agent tool use")
        self.assertEqual(result.revisions, 1)
        self.assertTrue(result.review.approved)
        self.assertIn("[S1]", result.answer)
        self.assertTrue(any(event.agent == "Reviser" for event in result.events))

    def test_missing_note_match_is_transparent_and_no_revision_is_possible(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            result = StudyCrew(self.knowledge(folder), DemoChatProvider()).run(
                "volcanic geology", max_revisions=0
            )
        self.assertEqual(result.sources, ())
        self.assertIn("could not find", result.answer.casefold())
        self.assertEqual(result.revisions, 0)

    def test_goal_mode_and_revision_bounds_are_validated(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            crew = StudyCrew(self.knowledge(folder), DemoChatProvider())
            with self.assertRaises(ValueError):
                crew.run(" ")
            with self.assertRaises(ValueError):
                crew.run("AI", mode="write-files")
            with self.assertRaises(ValueError):
                crew.run("AI", max_revisions=5)


if __name__ == "__main__":
    unittest.main()
