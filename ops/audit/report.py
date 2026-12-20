"""Pure: the data of AUDIT.md for its template, the file it is written to, and the commit message that says what was found."""
from core import execution
from core.commit import Commit
from core.shape import Shape, Text
from ops.audit import MODEL
from ops.audit.findings import Answered, CheckedFinding

REPORT = "AUDIT.md"      # a file of the repository, written from its root
TEMPLATE = "report.md.j2"      # a file that ships with this operation, written relative to the operation's folder


class Entry(Shape):
    sentence: str      # escaped: a quoted link must not become a link in AUDIT.md
    property: Text
    proposed: bool      # the property is not a row of TRAIL.md
    quote_file: Text
    quote: str      # escaped as the sentence is


class FileFindings(Shape):
    file: Text
    findings: tuple[Entry, ...]


class Report(Shape):
    """What the template of AUDIT.md places: every value is already decided here, so the template only places and loops."""
    when: str
    commit: str
    model: str
    turns: str      # a number, or "unknown"
    cost: str      # dollars rounded to four places, or "unknown"
    kept: int      # findings whose quotation was found in the file named
    left_out: int      # findings whose quotation was not
    by_file: tuple[FileFindings, ...]      # the kept findings, grouped by the file they name
    clean: tuple[str, ...]


def report_data(findings: tuple[CheckedFinding, ...], answer: Answered, this: execution.Execution) -> Report:
    """The data of AUDIT.md. A found quotation does not verify a finding, and the report says only that the quotation was found."""
    kept = [f for f in findings if f.quote_found]
    return Report(when=this.started.strftime("%d %b %Y, %H:%M ET"), commit=this.head, model=MODEL,
                  turns="unknown" if answer.turns is None else str(answer.turns), cost="unknown" if answer.cost_usd is None else f"${round(answer.cost_usd, 4)}",
                  kept=len(kept), left_out=len(findings) - len(kept),
                  by_file=tuple(FileFindings(file=file, findings=tuple(entry(f) for f in kept if f.file == file)) for file in dict.fromkeys(f.file for f in kept)),
                  clean=answer.value.clean)


def entry(f: CheckedFinding) -> Entry:
    return Entry(sentence=escaped(f.sentence), property=f.property, proposed=bool(f.new_property), quote_file=f.quote_file, quote=escaped(f.quote))


def escaped(text: str) -> str:
    return text.replace("](", "]" + chr(92) + "(")      # a quoted link must not become a link in AUDIT.md


def commit_for(findings: tuple[CheckedFinding, ...]) -> Commit:
    kept = [f for f in findings if f.quote_found]
    news = sorted({f.new_property for f in kept if f.new_property})
    return Commit(type="audit", subject=f"{len(kept)} findings, {len(findings) - len(kept)} left out, against TRAIL.md",
                  trail=tuple(f.property for f in kept if not f.new_property), new=tuple(news))
