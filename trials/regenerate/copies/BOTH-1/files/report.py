"""Pure: the data of the report and the commit message, made from the checked findings."""
from core import commit, execution
from core.shape import Shape
from ops.audit import MODEL
from ops.audit.findings import CheckedFinding, Reply, collapse_whitespace

REPORT = "AUDIT.md"  # the report file: from the repository root
TEMPLATE = "report.md.j2"  # the report's template: relative to the operation's folder


class ShownFinding(Shape):
    sentence: str
    property: str
    proposed: bool  # the property is a new one proposed by the model
    quote_file: str
    quote: str


class FileFindings(Shape):
    file: str
    findings: tuple[ShownFinding, ...]


class ReportData(Shape):
    when: str  # the start of the run
    commit: str  # the short hash the files are at
    model: str
    turns: str
    cost: str
    kept: int  # findings whose quotation was found
    left_out: int  # findings whose quotation was not found
    by_file: tuple[FileFindings, ...]
    clean: tuple[str, ...]  # the files the model says are fine


def kept_of(findings: tuple[CheckedFinding, ...]) -> tuple[CheckedFinding, ...]:
    """The findings whose quotation was found."""
    return tuple(f for f in findings if f.quote_found)


def left_out_of(findings: tuple[CheckedFinding, ...]) -> int:
    """How many findings have no quotation found."""
    return sum(1 for f in findings if not f.quote_found)


def turns_shown(turns: int | None) -> str:
    """The turns as text."""
    return "unknown" if turns is None else str(turns)


def cost_shown(cost_usd: float | None) -> str:
    """The cost as text, in dollars."""
    return "unknown" if cost_usd is None else f"${cost_usd:.4f}"


def escape_links(text: str) -> str:
    """The text with each link opening broken, so it cannot make a link."""
    return text.replace("](", "]\\(")


def shown(finding: CheckedFinding) -> ShownFinding:
    """The finding as the report shows it."""
    return ShownFinding(
        sentence=escape_links(collapse_whitespace(finding.sentence)),
        property=finding.property,
        proposed=bool(finding.new_property),
        quote_file=finding.quote_file,
        quote=escape_links(collapse_whitespace(finding.quote)),
    )


def grouped_by_file(findings: tuple[CheckedFinding, ...]) -> tuple[FileFindings, ...]:
    """The kept findings grouped by file, files in order of first appearance."""
    kept = kept_of(findings)
    files = tuple(dict.fromkeys(f.file for f in kept))
    return tuple(
        FileFindings(file=name, findings=tuple(shown(f) for f in kept if f.file == name))
        for name in files
    )


def report_data(findings: tuple[CheckedFinding, ...], reply: Reply, this: execution.Execution) -> ReportData:
    """Everything the template places."""
    return ReportData(
        when=this.started.strftime("%d %b %Y, %H:%M ET"),
        commit=this.head,
        model=MODEL,
        turns=turns_shown(reply.turns),
        cost=cost_shown(reply.cost_usd),
        kept=len(kept_of(findings)),
        left_out=left_out_of(findings),
        by_file=grouped_by_file(findings),
        clean=reply.value.clean,
    )


def commit_message(findings: tuple[CheckedFinding, ...]) -> commit.Commit:
    """The commit message that says what the audit found."""
    kept = kept_of(findings)
    return commit.Commit(
        type="audit",
        subject=f"{len(kept)} findings, {left_out_of(findings)} left out, against TRAIL.md",
        trail=tuple(sorted({f.property for f in kept if f.new_property is None})),
        new=tuple(sorted({f.new_property for f in kept if f.new_property is not None})),
    )
