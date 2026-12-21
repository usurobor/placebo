"""The shapes of the audit: what the model answers, what is kept of it, and what the report shows."""
from core.shape import Shape, Text


class Finding(Shape):
    file: Text      # the text that needs correction, from the repository root
    property: Text      # the exact TRAIL.md label, or a new word when new_property is the same word
    new_property: Text | None = None      # the same word as property when none in TRAIL.md fits
    sentence: Text      # what the text says and what the evidence shows instead
    quote_file: Text      # the file the quotation is copied from
    quote: Text

    @property
    def proposed(self) -> bool:
        return self.new_property is not None


class Reply(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]      # the files in scope that were checked and found fine


class Answer(Shape):
    """The reply that was accepted, and what the calls to get it took."""
    reply: Reply
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]


class Verdict(Shape):
    kept: tuple[Finding, ...]      # the quotation is in the file it names
    left_out: tuple[Finding, ...]


class FileFindings(Shape):
    file: Text
    findings: tuple[Finding, ...]


class Report(Shape):
    when: Text
    commit: Text
    model: Text
    turns: Text
    cost: Text
    kept: int
    left_out: int
    by_file: tuple[FileFindings, ...]
    clean: tuple[Text, ...]
