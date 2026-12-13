"""Command-line interface for StudyCrew."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .crew import StudyCrew
from .errors import StudyCrewError
from .knowledge import KnowledgeBase
from .providers import DemoChatProvider, OllamaChatProvider
from .render import render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="studycrew", description="A local-first multi-agent study coach.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    ask = subparsers.add_parser("ask", help="plan, retrieve local notes, write, and review")
    ask.add_argument("goal", help="topic or learning goal")
    ask.add_argument("--mode", choices=("explain", "plan", "quiz"), default="explain")
    ask.add_argument("--kb", required=True, help="folder containing local .md, .rst, or .txt notes")
    ask.add_argument("--provider", choices=("demo", "ollama"), default="demo")
    ask.add_argument("--model", default="llama3.2", help="local Ollama model name")
    ask.add_argument("--base-url", default="http://localhost:11434", help="Ollama server URL")
    ask.add_argument("--timeout", type=float, default=120.0, help="Ollama request timeout in seconds")
    ask.add_argument("--top-k", type=int, default=4, help="local note excerpts per search (1-10)")
    ask.add_argument("--max-revisions", type=int, choices=(0, 1), default=1, help="maximum reviewer revision rounds")
    ask.add_argument("--format", choices=("markdown", "json"), default="markdown")
    ask.add_argument("--verbose", action="store_true", help="include the agent execution trace")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        knowledge = KnowledgeBase(args.kb)
        provider = (
            DemoChatProvider() if args.provider == "demo" else
            OllamaChatProvider(args.base_url, args.model, args.timeout)
        )
        result = StudyCrew(knowledge, provider, top_k=args.top_k).run(
            args.goal, mode=args.mode, max_revisions=args.max_revisions
        )
        if args.format == "json":
            print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        else:
            print(render_markdown(result, verbose=args.verbose))
        if not result.review.approved:
            print("StudyCrew: reviewer could not approve the draft; inspect the cited notes.", file=sys.stderr)
            return 2
        return 0
    except (StudyCrewError, OSError, ValueError) as exc:
        print(f"studycrew: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
