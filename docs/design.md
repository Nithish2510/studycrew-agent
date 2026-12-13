# Design notes

## Run lifecycle

1. The Planner receives a goal and one of three modes: `explain`, `plan`, or `quiz`.
2. It returns a bounded plan and up to three tool calls. Only `search_knowledge` is accepted.
3. The Knowledge tool searches local text chunks and returns source IDs, paths, and line ranges.
4. The Tutor or Quizmaster drafts an answer using the retrieved excerpts.
5. The Reviewer checks citation IDs and asks for a correction when the draft is missing or misusing them.
6. The Reviser can run once. StudyCrew returns the final draft and review state either way.

## Retrieval

Notes are split into small line-based chunks. A dependency-free BM25-style lexical score ranks chunks; it is useful for a compact demo but does not understand synonyms, paraphrases, or semantic similarity. Search results preserve relative paths and line ranges for inspection.

## Provider boundary

The `chat(system, user, json_mode=False)` boundary keeps orchestration independent from the model. `OllamaChatProvider` uses Ollama's local chat endpoint; `DemoChatProvider` is a deterministic test double. Replacing either provider does not change the tool allowlist or workflow.

## State and side effects

The first release is stateless between invocations. It does not create a database, write generated answers to the knowledge folder, execute returned code, or perform network search. The only network request is the configured model endpoint when the Ollama provider is selected.
