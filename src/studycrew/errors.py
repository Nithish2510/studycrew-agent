"""Typed errors for readable CLI diagnostics."""


class StudyCrewError(Exception):
    """Base error surfaced to the command-line user."""


class KnowledgeBaseError(StudyCrewError):
    """Raised when the selected local knowledge folder is invalid."""


class ProviderError(StudyCrewError):
    """Raised when the configured model provider cannot complete a request."""


class AgentOutputError(StudyCrewError):
    """Raised when an agent produces an unusable response."""
