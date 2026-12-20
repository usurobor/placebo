"""Effects: what an operation uses to ask a model: `llm.generate` for a reply in a set form, and `llm.describe` for the text that tells a model that form."""
from core._llm import Answer, Failed, describe, generate

__all__ = ["Answer", "Failed", "describe", "generate"]
