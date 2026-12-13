"""Chat-provider interface and an Ollama REST adapter."""

from __future__ import annotations

import json
from collections.abc import Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from .errors import ProviderError


class OllamaChatProvider:
    """Call Ollama's local `/api/chat` endpoint using only the Python standard library."""

    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.2", timeout: float = 120.0):
        parts = urlsplit(base_url)
        if parts.scheme not in {"http", "https"} or not parts.netloc:
            raise ValueError("base_url must be an absolute HTTP or HTTPS URL.")
        if not model.strip():
            raise ValueError("model name cannot be blank.")
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero.")
        self.endpoint = base_url.rstrip("/") + "/api/chat"
        self.model = model.strip()
        self.timeout = timeout

    def chat(self, system: str, user: str, *, json_mode: bool = False) -> str:
        payload: dict[str, object] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "options": {"temperature": 0.2},
        }
        if json_mode:
            payload["format"] = "json"
        request = Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read(500).decode("utf-8", errors="replace")
            raise ProviderError(f"Ollama returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise ProviderError(
                f"Cannot reach Ollama at {self.endpoint}. Start Ollama and check the selected model. ({exc})"
            ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError("Ollama returned a response that was not valid UTF-8 JSON.") from exc

        message = body.get("message") if isinstance(body, Mapping) else None
        content = message.get("content") if isinstance(message, Mapping) else None
        if not isinstance(content, str):
            raise ProviderError("Ollama response did not contain message.content text.")
        return content.strip()


class DemoChatProvider:
    """Deterministic test double for tutorials and offline pipeline checks; it is not an LLM."""

    def chat(self, system: str, user: str, *, json_mode: bool = False) -> str:
        role = system.splitlines()[0].strip().casefold() if system else ""
        try:
            payload = json.loads(user)
        except json.JSONDecodeError:
            payload = {"goal": user}
        goal = str(payload.get("goal", "your study topic"))
        mode = str(payload.get("mode", "explain"))
        sources = payload.get("sources", [])
        source_id = sources[0].get("source_id", "S1") if sources and isinstance(sources[0], dict) else "S1"

        if "role: planner" in role:
            result = {
                "summary": f"Study {goal[:100]}",
                "steps": ["Find relevant notes", "Build a focused explanation", "Check the citations"],
                "tool_calls": [{"name": "search_knowledge", "arguments": {"query": goal[:160]}}],
            }
            return json.dumps(result)
        if "role: reviewer" in role:
            answer = str(payload.get("answer", ""))
            citations = {item.get("source_id") for item in sources if isinstance(item, dict)}
            cited = set(__import__("re").findall(r"\[(S\d+)\]", answer))
            valid = cited.issubset(citations) and (not sources or bool(cited))
            result = {"approved": valid, "feedback": "Citations match the retrieved notes." if valid else "Add valid source citations to the answer."}
            return json.dumps(result)
        if "role: reviser" in role:
            excerpt = str(sources[0].get("text", "")) if sources and isinstance(sources[0], dict) else ""
            if len(excerpt) > 220:
                excerpt = excerpt[:220].rsplit(" ", 1)[0].rstrip() + "..."
            if not excerpt:
                return "I could not find matching material in the selected notes. Add a relevant Markdown or text file and try again."
            return f"## Revised answer\n\nThe notes describe: {excerpt} [{source_id}]\n\nUse this as a starting point and check the cited note for its full context."
        if "role: quizmaster" in role or mode == "quiz":
            excerpt = str(sources[0].get("text", "")) if sources and isinstance(sources[0], dict) else ""
            if len(excerpt) > 180:
                excerpt = excerpt[:180].rsplit(" ", 1)[0].rstrip() + "..."
            if not excerpt:
                return "I could not find notes for a grounded quiz. Add topic notes and run this again."
            return (
                f"## Quick quiz: {goal}\n\n1. What is one central idea in the selected note?\n"
                f"2. Which detail supports that idea?\n3. Explain the idea in your own words.\n\n"
                f"**Answer guide:** The note says: {excerpt} [{source_id}]"
            )
        if mode == "plan":
            excerpt = str(sources[0].get("text", "")) if sources and isinstance(sources[0], dict) else ""
            if len(excerpt) > 160:
                excerpt = excerpt[:160].rsplit(" ", 1)[0].rstrip() + "..."
            citation = f" [{source_id}]" if excerpt else ""
            return (
                f"## Study plan: {goal}\n\n1. Review the key terms.\n2. Explain the main idea from memory.\n"
                f"3. Solve a short practice question.\n4. Revisit the note and correct gaps.\n\n"
                f"Starting point: {excerpt}{citation}" if excerpt else
                f"## Study plan: {goal}\n\n1. List what you already know.\n2. Study one concept at a time.\n3. Test recall.\n4. Review mistakes.\n\nNo matching note was found; add material to ground this plan."
            )
        excerpt = str(sources[0].get("text", "")) if sources and isinstance(sources[0], dict) else ""
        if len(excerpt) > 240:
            excerpt = excerpt[:240].rsplit(" ", 1)[0].rstrip() + "..."
        if not excerpt:
            return "I could not find matching notes for a source-grounded explanation. Add a relevant note and try again."
        return f"## {goal}\n\nThe retrieved note explains: {excerpt} [{source_id}]\n\nTry restating this idea and compare your version with the cited note."
