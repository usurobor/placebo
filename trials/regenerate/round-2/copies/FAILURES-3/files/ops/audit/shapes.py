"""Pure: the shapes of the audit: the model's reply, and the data the report is rendered from. Also the names of the files the audit reads and writes."""
from base.shape import Shape

INSTRUCTION_FILE = "instruction.md"      # relative to the operation's folder
TEMPLATE_FILE = "report.md.j2"      # relative to the operation's folder
TRAIL_FILE = "TRAIL.md"
REPORT_FILE = "AUDIT.md"
MODEL = "claude-opus-5-5"
MOST_TURNS = 60


class Finding(Shape):
    file: str
    property: str
    new_property: str | None = None
    sentence: str
    quote_file: str
    quote: str


class Reply(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[str, ...]


class Asked(Shape):
    reply: Reply
    turns: int | None
    cost_usd: float | None
    models: tuple[str, ...]


class FindingView(Shape):
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class FileGroup(Shape):
    file: str
    findings: tuple[FindingView, ...]


class Report(Shape):
    when: str
    commit: str
    model: str
    turns: str
    cost: str
    kept: int
    left_out: int
    by_file: tuple[FileGroup, ...]
    clean: tuple[str, ...]
