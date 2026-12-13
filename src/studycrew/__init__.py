"""Local-first multi-agent study assistant."""

from .crew import StudyCrew
from .models import StudyResult
from .providers import DemoChatProvider, OllamaChatProvider

__all__ = ["DemoChatProvider", "OllamaChatProvider", "StudyCrew", "StudyResult"]
__version__ = "0.1.0"
