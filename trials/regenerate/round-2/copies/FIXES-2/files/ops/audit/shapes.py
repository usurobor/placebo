"""The shapes of the operation: the model's reply, what was heard, the audit that follows, and what the report shows."""
from core.shape import Shape, Text


class Finding(Shape):
    file: Text
    property: Text
    new_property: Text | None = None
    sentence: Text
    quote_file: Text
    quote: Text

    @property
    def proposed(self) -> bool:
        return self.new_property is not None


class Reply(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[Text, ...]


class Heard(Shape):
    reply: Reply
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]


class Audit(Shape):
    kept: tuple[Finding, ...]
    left_out: int
    clean: tuple[str, ...]
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]


class FileFindings(Shape):
    file: str
    findings: tuple[Finding, ...]


class ReportView(Shape):
    when: str
    commit: str
    model: str
    turns: str
    cost: str
    kept: int
    left_out: int
    by_file: tuple[FileFindings, ...]
    clean: tuple[str, ...]
