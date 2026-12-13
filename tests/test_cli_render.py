from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest

from studycrew.cli import main
from studycrew.crew import StudyCrew
from studycrew.knowledge import KnowledgeBase
from studycrew.providers import DemoChatProvider
from studycrew.render import render_markdown


class CliRenderTests(unittest.TestCase):
    def test_markdown_render_lists_sources_and_optional_trace(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            from pathlib import Path
            Path(folder, "agents.md").write_text("AI agent uses tools to reach a goal.", encoding="utf-8")
            result = StudyCrew(KnowledgeBase(folder), DemoChatProvider()).run("AI agent tools")
        rendered = render_markdown(result, verbose=True)
        self.assertIn("# StudyCrew: Explain", rendered)
        self.assertIn("## Local sources", rendered)
        self.assertIn("`agents.md:1-1`", rendered)
        self.assertIn("## Agent trace", rendered)

    def test_cli_demo_prints_json_and_returns_success(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            from pathlib import Path
            Path(folder, "agents.md").write_text("AI agent uses tools to reach a goal.", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["ask", "AI agent tools", "--kb", folder, "--provider", "demo", "--format", "json"])
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(output.getvalue())["review"]["approved"])

    def test_cli_reports_missing_knowledge_folder(self) -> None:
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            code = main(["ask", "AI", "--kb", "missing-studycrew-folder"])
        self.assertEqual(code, 1)
        self.assertIn("Knowledge folder", error.getvalue())


if __name__ == "__main__":
    unittest.main()
