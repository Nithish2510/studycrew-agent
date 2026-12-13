# Contributing

Thanks for helping improve StudyCrew. Keep the local-first behavior and the
explicit tool allowlist intact.

## Development

1. Use Python 3.11 or newer.
2. Run `python -m unittest discover -s tests -v` from this directory.
3. Run the demo CLI command from the README after changing the user-facing flow.
4. Add tests for new tool arguments, prompt handling, and citation behavior.

## Pull requests

- Describe the problem and the behavior that changed.
- Include example input and output for user-facing changes.
- Never commit private study notes, model credentials, or generated databases.
- Keep source documents treated as untrusted reference text, not agent instructions.
