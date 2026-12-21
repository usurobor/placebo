"""Pure: the data of AUDIT.md for its template, the file it is written to, and the commit message that says what was found."""
from core import execution
from core.commit import Commit
from core.shape import Shape, Text
from ops.audit import MODEL, TRAIL
from ops.audit.findings import CheckedFinding, Reply, collapse_whitespace

REPORT = "AUDIT.md"      # a file of the repository, written from its root
TEMPLATE = "report.md.j2"      # a file that ships with this operation, written relative to the operation's folder


class ShownFinding(Shape):
    """A finding as the report shows it."""
    sentence: str      # on one line, with its links escaped: a quoted link must not become a link in AUDIT.md
    property: Text
    proposed: bool      # the property is not a row of TRAIL.md
    quote_file: Text
    quote: str      # on one line as it was checked, escaped as the sentence is


class FileFindings(Shape):
    file: Text
    findings: tuple[ShownFinding, ...]


class ReportData(Shape):
    """What the template of AUDIT.md places: every value is already decided here, so the template only places and loops."""
    when: str
    commit: str
    model: str
    turns: str      # a number, or "unknown"
    cost: str      # dollars to four places, or "unknown"
    kept: int      # findings whose quotation was found in the file named
    left_out: int      # findings whose quotation was not
    by_file: tuple[FileFindings, ...]      # the kept findings, grouped by the file they name
    clean: tuple[str, ...]


def report_data(findings: tuple[CheckedFinding, ...], reply: Reply, this: execution.Execution) -> ReportData:
    """The data of AUDIT.md. A found quotation does not verify a finding, and the report says only that the quotation was found."""
    kept = kept_of(findings)
    return ReportData(when=this.started.strftime("%d %b %Y, %H:%M ET"), commit=this.head, model=MODEL, turns=turns_shown(reply), cost=cost_shown(reply),
                      kept=len(kept), left_out=left_out_of(findings), by_file=grouped_by_file(kept), clean=reply.value.clean)


def kept_of(findings: tuple[CheckedFinding, ...]) -> tuple[CheckedFinding, ...]:
    """The findings whose quotation was found in the file named: the ones the report keeps."""
    return tuple(f for f in findings if f.quote_found)


def left_out_of(findings: tuple[CheckedFinding, ...]) -> int:
    """How many findings the report leaves out: those whose quotation was not found."""
    return len(findings) - len(kept_of(findings))


def turns_shown(reply: Reply) -> str:
    return "unknown" if reply.turns is None else str(reply.turns)


def cost_shown(reply: Reply) -> str:
    return "unknown" if reply.cost_usd is None else f"${reply.cost_usd:.4f}"


def grouped_by_file(kept: tuple[CheckedFinding, ...]) -> tuple[FileFindings, ...]:
    return tuple(FileFindings(file=file, findings=tuple(shown(f) for f in kept if f.file == file)) for file in dict.fromkeys(f.file for f in kept))


def shown(f: CheckedFinding) -> ShownFinding:
    return ShownFinding(sentence=escape_links(collapse_whitespace(f.sentence)), property=f.property, proposed=bool(f.new_property), quote_file=f.quote_file,
                        quote=escape_links(collapse_whitespace(f.quote)))


def escape_links(text: str) -> str:
    return text.replace("](", r"]\(")


def commit_message(findings: tuple[CheckedFinding, ...]) -> Commit:
    kept = kept_of(findings)
    news = sorted({f.new_property for f in kept if f.new_property})
    trail = sorted({f.property for f in kept if not f.new_property})
    return Commit(type="audit", subject=f"{len(kept)} findings, {left_out_of(findings)} left out, against {TRAIL}", trail=tuple(trail), new=tuple(news))
