"""Pure: what an operation uses to make a commit message: the typed value and what it is made of, and its text read into a value and written from one."""
from core._commit import Commit, CommitType, Subject, from_text, to_text, why_not_a_message
from core._rules import Rejected

__all__ = ["Commit", "CommitType", "Rejected", "Subject", "from_text", "to_text", "why_not_a_message"]
