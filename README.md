# StudyCrew

StudyCrew is a local-first **multi-agent AI study coach** written in Python. A Planner agent breaks down a learning goal and requests searches; a read-only Knowledge tool retrieves excerpts from your local notes; a Tutor or Quizmaster drafts study material; and an independent Reviewer checks the draft's citations. If the review finds a problem, a Reviser gets one bounded attempt to fix it.

Run it with a real local model through Ollama, or use the deterministic demo provider to learn and test the workflow without a model download. The demo provider is a test double; it is not generative AI.

## Agent workflow

```text
Goal → Planner → local search tool → Tutor / Quizmaster → Reviewer → optional Reviser
```

- **Planner:** proposes short steps and up to three `search_knowledge` tool calls.
- **Knowledge tool:** searches only `.md`, `.markdown`, `.rst`, and `.txt` files under the folder you select. It never executes files.
- **Tutor:** explains a topic or drafts a study plan from the retrieved excerpts.
- **Quizmaster:** creates a short practice quiz from the retrieved excerpts.
- **Reviewer:** checks whether the answer uses available citation IDs and includes citations when notes were retrieved.
- **Reviser:** can fix a rejected draft once. The loop is bounded so the agents cannot run indefinitely.

Only the allowlisted local search tool is available. The agent crew cannot run shell commands, browse the web, or write to your notes.

## Install

Python 3.11 or newer is required. The Python package has no third-party dependencies.

```powershell
python -m pip install .
```

For source checkouts without installing:

```powershell
$env:PYTHONPATH = "src"
python -m studycrew --help
```

## Try it without downloading a model

```powershell
studycrew ask "Explain how an AI agent uses tools" `
  --mode explain `
  --kb examples/knowledge `
  --provider demo `
  --verbose
```

The `demo` provider makes a deterministic response so you can exercise the CLI, tool router, citation format, and agent trace offline. Its output is illustrative, not an AI-generated lesson.

## Run with a local AI model

1. Install and start [Ollama](https://ollama.com/).
2. Download a model once, for example: `ollama pull llama3.2`.
3. Run StudyCrew against the default local Ollama endpoint:

```powershell
studycrew ask "Explain how retrieval-augmented generation works" `
  --mode explain `
  --kb examples/knowledge `
  --provider ollama `
  --model llama3.2
```

The Ollama adapter uses its non-streaming chat endpoint. By default, prompts and selected note excerpts go to `http://localhost:11434`, on your machine. If you point `--base-url` at another server, that server receives the prompt and excerpts.

## Modes

```powershell
studycrew ask "AI agent safety" --mode explain --kb examples/knowledge --provider demo
studycrew ask "Prepare a one-week RAG study schedule" --mode plan --kb examples/knowledge --provider demo
studycrew ask "Test me on retrieval" --mode quiz --kb examples/knowledge --provider demo
```

Useful options:

| Option | Default | Purpose |
| --- | --- | --- |
| `--kb` | Required | Local folder of Markdown or text notes. |
| `--provider` | `demo` | Choose `demo` or `ollama`. |
| `--model` | `llama3.2` | Ollama model name. |
| `--base-url` | `http://localhost:11434` | Ollama server URL. |
| `--timeout` | `120` | Model request timeout in seconds. |
| `--top-k` | `4` | Excerpts per search, from 1 to 10. |
| `--max-revisions` | `1` | Reviewer correction rounds, 0 or 1. |
| `--format` | `markdown` | Print `markdown` or structured `json`. |
| `--verbose` | Off | Include each agent/tool event in Markdown output. |

## Grounding and citations

The local retriever ranks note chunks using a small BM25-style lexical score. Results get labels such as `[S1]`; the answer links those labels to the selected file and line range. The Reviewer flags unknown citation IDs and asks for citations when notes were used. This is a consistency check, not proof that a generated claim is correct. Always open the cited note and verify important details.

## Example knowledge folder

`examples/knowledge/` contains three short, synthetic learning notes about agents, retrieval, and evaluation. Use them as a starting point or point `--kb` at a folder of your own `.md`, `.rst`, or `.txt` files. StudyCrew skips unsupported file types, files over 1 MB, unreadable files, and symlinks that resolve outside the selected folder.

## Repository map

```text
src/studycrew/   Planner, tutor, quizmaster, reviewer, retriever, provider, and CLI
tests/           unit tests for routing, retrieval, providers, agents, and CLI
examples/        synthetic notes and a sample agent trace
docs/            design, prompt-safety notes, known limits, and interview prep
```

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

## Safe-use limits

StudyCrew is an educational prototype. Local models can make mistakes, retrieved notes can be incomplete, and citation checks can miss unsupported wording. It does not verify answers against an external authority, grade students, or make decisions about people. Avoid sending private notes to a remote model endpoint. See [design](docs/design.md), [prompt safety](docs/prompt-safety.md), and [known limits](docs/limits.md).

