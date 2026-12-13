# Model provider

StudyCrew separates its agent workflow from the language model with a small
`chat(system, user, json_mode=False)` interface.

## Ollama adapter

`OllamaChatProvider` sends a JSON `POST` to `<base-url>/api/chat`, with system
and user messages and `stream: false`. Planner and Reviewer requests set
`format: "json"`. Responses are read from `message.content`. This follows
[Ollama's chat API reference](https://docs.ollama.com/api/chat).

The default base URL is `http://localhost:11434`, so goals and retrieved notes
are sent to the local Ollama server. If you configure a remote URL, that server
receives the same text. The adapter does not add authentication or cloud routing.

## Demo adapter

`DemoChatProvider` is deterministic and makes no network calls. It exercises
the Planner, writer, Reviewer, citation, and revision paths. Its templates are
not a substitute for an actual language model and are labeled accordingly in
the README and CLI options.
