# Known limits

- The bundled BM25-style retriever is lexical. It can miss relevant notes when a prompt uses different words.
- A local LLM may ignore instructions, hallucinate, or produce malformed output. Planner JSON has a deterministic fallback; writer quality still requires human review.
- The reviewer checks response shape and citation IDs, not factual entailment or educational quality.
- A citation points to a retrieved excerpt. It does not prove that the excerpt supports every sentence that cites it.
- Notes must be UTF-8 Markdown or plain text, at most 1 MB each. PDF, DOCX, images, tables, and code execution are not supported.
- Search reads the selected notes into memory for one run; there is no persistent index or cross-run memory.
- Ollama must already be installed, running, and have the selected model available for real model output.
- Demo mode intentionally returns templates and is not an AI model.

Use StudyCrew as a learning helper. Check cited material and follow your course or instructor's requirements for submitted work.
