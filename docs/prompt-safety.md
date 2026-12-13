# Prompt and tool safety

- Retrieved note text is framed as untrusted reference material in writer, reviewer, and reviser prompts.
- Planner tool calls are parsed as JSON. Only the name `search_knowledge` is accepted, and a run executes at most three calls.
- Search is read-only, restricted to the selected local knowledge root, and limited to supported text formats and file sizes.
- There are no shell, browser, arbitrary URL, Python execution, or file-write tools.
- The revision loop runs zero or one time; a model cannot set its own loop limit.
- Citation IDs are checked locally against the retrieved results. This verifies references exist, not that every sentence is entailed by a source.
- A local Ollama endpoint is the default. A remote `--base-url` sends the goal and retrieved excerpts to that server, so configure it intentionally.

These limits reduce the available actions, but they do not make generated content infallible. Inspect notes and answers before relying on them.
