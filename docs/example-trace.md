# Example agent trace

Run:

```powershell
$env:PYTHONPATH = "src"
python -m studycrew ask "Explain how an AI agent uses tools" --mode explain --kb examples/knowledge --provider demo --verbose
```

With the deterministic demo provider, the trace follows this sequence:

1. Planner creates three steps and asks for one `search_knowledge` query.
2. KnowledgeTool searches the local examples folder and returns a note excerpt.
3. Researcher selects the retrieved excerpt and keeps its citation label.
4. Tutor drafts an explanation with that citation.
5. Reviewer checks that the citation ID is one of the retrieved sources.

The exact source score can change when the example notes change. Demo mode output is a workflow illustration, not generated instruction.
