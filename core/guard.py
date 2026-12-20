"""Pure: what the commit-message hook and the push guard use: every rule a message breaks, one call, and running rules of their own over any value."""
from core._commit import Message, rejections_of_message
from core._rules import Rejection, check

__all__ = ["Message", "Rejection", "check", "rejections_of_message"]
