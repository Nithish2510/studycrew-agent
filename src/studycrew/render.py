"""Human-readable output rendering."""

from __future__ import annotations

from .models import StudyResult


def render_markdown(result: StudyResult, *, verbose: bool = False) -> str:
    lines = [
        f"# StudyCrew: {result.mode.title()}",
        "",
        f"**Goal:** {result.goal}",
        "",
        "## Agent plan",
        "",
        result.plan.summary,
        "",
    ]
    lines.extend(f"{index}. {step}" for index, step in enumerate(result.plan.steps, start=1))
    lines.extend(["", "## Study material", "", result.answer, "", "## Review", ""])
    review_state = "approved" if result.review.approved else "needs your review"
    lines.append(f"Reviewer status: **{review_state}**")
    if result.review.feedback:
        lines.append(result.review.feedback)
    lines.extend(["", "## Local sources", ""])
    if result.sources:
        for source in result.sources:
            lines.append(f"- **[{source.source_id}]** `{source.path}:{source.start_line}-{source.end_line}`")
    else:
        lines.append("- No matching local notes were retrieved.")
    if verbose:
        lines.extend(["", "## Agent trace", ""])
        lines.extend(f"- **{event.agent} / {event.action}:** {event.detail}" for event in result.events)
    lines.append("")
    return "\n".join(lines)
