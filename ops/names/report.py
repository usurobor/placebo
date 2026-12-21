"""Pure: the data of NAMES.md for its template, the file it is written to, and the commit message that says how many findings were kept."""
from core import execution
from core.commit import Commit
from core.shape import Shape, Text
from ops.names import MODEL
from ops.names.findings import CheckedFinding, Reply, collapse_whitespace

REPORT = "NAMES.md"      # a file of the repository, written from its root
TEMPLATE = "report.md.j2"      # a file that ships with this operation, written relative to the operation's folder


class ShownFinding(Shape):
    """A finding as the report shows it."""
    name: Text
    taken_for: str      # on one line, with its links escaped: a quoted link must not become a link in NAMES.md
    better: Text
    quote: str      # on one line as it was checked, escaped as taken_for is


class FileFindings(Shape):
    file: Text
    findings: tuple[ShownFinding, ...]


class ReportData(Shape):
    """What the template of NAMES.md places: every value is already decided here, so the template only places and loops."""
    when: str
    commit: str
    model: str
    folder: Text
    turns: str      # a number, or "unknown"
    cost: str      # dollars to four places, or "unknown"
    kept: int      # findings whose quotation was found in the file named
    left_out: int      # findings whose quotation was not
    by_file: tuple[FileFindings, ...]      # the kept findings, grouped by the file they name


def report_data(folder: str, findings: tuple[CheckedFinding, ...], reply: Reply, this: execution.Execution) -> ReportData:
    """The data of NAMES.md. A found quotation does not verify a finding, and the report says only that the quotation was found."""
    kept = kept_of(findings)
    return ReportData(when=this.started.strftime("%d %b %Y, %H:%M ET"), commit=this.head, model=MODEL, folder=folder, turns=turns_shown(reply), cost=cost_shown(reply),
                      kept=len(kept), left_out=left_out_of(findings), by_file=grouped_by_file(kept))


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
    return ShownFinding(name=f.name, taken_for=escape_links(collapse_whitespace(f.taken_for)), better=f.better, quote=escape_links(collapse_whitespace(f.quote)))


def escape_links(text: str) -> str:
    return text.replace("](", r"]\(")


def commit_message(folder: str, findings: tuple[CheckedFinding, ...]) -> Commit:
    return Commit(type="chore", scope="names", subject=f"{len(kept_of(findings))} names kept, {left_out_of(findings)} left out, in {folder}")
