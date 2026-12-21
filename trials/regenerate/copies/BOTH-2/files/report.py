"""Pure: the data of the report and the commit message, made from the checked findings."""
from core import commit, execution, shape
from ops.audit import MODEL
from ops.audit.findings import CheckedFinding, Reply, collapse_whitespace

REPORT = "AUDIT.md"      # the report this operation writes: from the repository root
TEMPLATE = "report.md.j2"      # the report's template, relative to the operation's folder


class ShownFinding(shape.Shape):
    sentence: str      # what the text says and what the evidence shows, links escaped
    property: str      # the row of TRAIL.md, or the new word
    proposed: bool      # the property is a proposed new row
    quote_file: str      # the file the quotation is from
    quote: str      # the quotation, links escaped


class FileFindings(shape.Shape):
    file: str      # the text that needs correction
    findings: tuple[ShownFinding, ...]      # its kept findings, in order


class ReportData(shape.Shape):
    when: str      # when the run began
    commit: str      # the short hash of the commit audited
    model: str      # the model that audited
    turns: str      # the turns taken, or "unknown"
    cost: str      # the cost in dollars, or "unknown"
    kept: int      # findings whose quotation was found
    left_out: int      # findings whose quotation was not found
    by_file: tuple[FileFindings, ...]      # kept findings grouped by file
    clean: tuple[str, ...]      # files the model says are fine


def kept_of(findings: tuple[CheckedFinding, ...]) -> tuple[CheckedFinding, ...]:
    """The findings whose quotation was found, in order."""
    return tuple(f for f in findings if f.quote_found)


def left_out_of(findings: tuple[CheckedFinding, ...]) -> int:
    """How many findings are left out because their quotation was not found."""
    return sum(1 for f in findings if not f.quote_found)


def turns_shown(turns: int | None) -> str:
    """The turns as text, or "unknown"."""
    return "unknown" if turns is None else str(turns)


def cost_shown(cost_usd: float | None) -> str:
    """The cost as dollars with four decimals, or "unknown"."""
    return "unknown" if cost_usd is None else f"${cost_usd:.4f}"


def escape_links(text: str) -> str:
    """The text with each "](" made "]\\(" so that it cannot make a link."""
    return text.replace("](", "]\\(")


def shown(finding: CheckedFinding) -> ShownFinding:
    """One finding as the report shows it."""
    return ShownFinding(
        sentence=escape_links(collapse_whitespace(finding.sentence)),
        property=finding.property,
        proposed=bool(finding.new_property),
        quote_file=finding.quote_file,
        quote=escape_links(collapse_whitespace(finding.quote)),
    )


def grouped_by_file(findings: tuple[CheckedFinding, ...]) -> tuple[FileFindings, ...]:
    """The kept findings by file, files in order of first appearance."""
    kept = kept_of(findings)
    files = tuple(dict.fromkeys(f.file for f in kept))
    return tuple(FileFindings(file=name, findings=tuple(shown(f) for f in kept if f.file == name)) for name in files)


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
    """The commit message that says how many findings were kept and which properties they name."""
    kept = kept_of(findings)
    return commit.Commit(
        type="audit",
        subject=f"{len(kept)} findings, {left_out_of(findings)} left out, against TRAIL.md",
        trail=tuple(sorted({f.property for f in kept if f.new_property is None})),
        new=tuple(sorted({f.new_property for f in kept if f.new_property is not None})),
    )
