"""Agent orchestration: plan, search, write, review, and one bounded revision."""

from __future__ import annotations

from .agents import PlannerAgent, ReviserAgent, ReviewerAgent, StudyWriterAgent
from .errors import AgentOutputError
from .knowledge import KnowledgeBase
from .models import AgentEvent, SearchResult, StudyResult
from .providers import DemoChatProvider, OllamaChatProvider
from .tools import LocalToolRouter

ALLOWED_MODES = {"explain", "plan", "quiz"}


class StudyCrew:
    """Coordinate specialized agents around a read-only, local-note search tool."""

    def __init__(self, knowledge: KnowledgeBase, provider: OllamaChatProvider | DemoChatProvider, *, top_k: int = 4):
        self.knowledge = knowledge
        self.provider = provider
        self.tools = LocalToolRouter(knowledge, top_k=top_k)
        self.planner = PlannerAgent(provider)
        self.writer = StudyWriterAgent(provider)
        self.reviewer = ReviewerAgent(provider)
        self.reviser = ReviserAgent(provider)

    def run(self, goal: str, *, mode: str = "explain", max_revisions: int = 1) -> StudyResult:
        goal = goal.strip()
        if not goal or len(goal) > 1000:
            raise ValueError("goal must contain 1 to 1000 characters.")
        if mode not in ALLOWED_MODES:
            raise ValueError("mode must be one of: " + ", ".join(sorted(ALLOWED_MODES)) + ".")
        if max_revisions not in {0, 1}:
            raise ValueError("max_revisions must be 0 or 1 to keep the agent loop bounded.")

        events: list[AgentEvent] = []
        plan = self.planner.plan(goal, mode)
        events.append(AgentEvent("Planner", "plan", f"{len(plan.steps)} steps; {len(plan.tool_calls)} search request(s)"))

        sources = []
        seen: set[tuple[str, int]] = set()
        for call in plan.tool_calls:
            found = self.tools.execute(call)
            events.append(AgentEvent("KnowledgeTool", "search_knowledge", f"query={call.query[:70]!r}; hits={len(found)}"))
            for source in found:
                key = (source.path, source.start_line)
                if key not in seen:
                    seen.add(key)
                    sources.append(source)
        # Re-number after merging multiple search results so every citation is unique.
        normalized_sources = tuple(
            SearchResult(f"S{index}", source.path, source.start_line, source.end_line, source.score, source.text)
            for index, source in enumerate(sources[:10], start=1)
        )
        events.append(AgentEvent("Researcher", "select_evidence", f"selected {len(normalized_sources)} local excerpt(s)"))

        answer = self.writer.write(goal, mode, plan, normalized_sources)
        writer_name = "Quizmaster" if mode == "quiz" else "Tutor"
        events.append(AgentEvent(writer_name, "draft", f"created {mode} response"))
        review = self.reviewer.review(goal, mode, answer, normalized_sources)
        events.append(AgentEvent("Reviewer", "review", "approved" if review.approved else review.feedback[:100]))
        revisions = 0
        if not review.approved and max_revisions:
            answer = self.reviser.revise(goal, mode, answer, review.feedback, normalized_sources)
            revisions = 1
            events.append(AgentEvent("Reviser", "revise", "applied reviewer feedback once"))
            review = self.reviewer.review(goal, mode, answer, normalized_sources)
            events.append(AgentEvent("Reviewer", "recheck", "approved" if review.approved else review.feedback[:100]))

        return StudyResult(goal, mode, plan, normalized_sources, answer, review, tuple(events), revisions)
