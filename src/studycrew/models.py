"""Records passed between agents and returned to callers."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class SearchResult:
    source_id: str
    path: str
    start_line: int
    end_line: int
    score: float
    text: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ToolCall:
    name: str
    query: str


@dataclass(frozen=True)
class Plan:
    summary: str
    steps: tuple[str, ...]
    tool_calls: tuple[ToolCall, ...]


@dataclass(frozen=True)
class Review:
    approved: bool
    feedback: str
    invalid_citations: tuple[str, ...] = ()


@dataclass(frozen=True)
class AgentEvent:
    agent: str
    action: str
    detail: str


@dataclass(frozen=True)
class StudyResult:
    goal: str
    mode: str
    plan: Plan
    sources: tuple[SearchResult, ...]
    answer: str
    review: Review
    events: tuple[AgentEvent, ...]
    revisions: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "goal": self.goal,
            "mode": self.mode,
            "plan": {
                "summary": self.plan.summary,
                "steps": list(self.plan.steps),
                "tool_calls": [call.__dict__ for call in self.plan.tool_calls],
            },
            "sources": [source.to_dict() for source in self.sources],
            "answer": self.answer,
            "review": {
                "approved": self.review.approved,
                "feedback": self.review.feedback,
                "invalid_citations": list(self.review.invalid_citations),
            },
            "events": [event.__dict__ for event in self.events],
            "revisions": self.revisions,
        }
