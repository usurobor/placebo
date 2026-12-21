"""Pure: the report of the audit and the commit message that says what it found."""
from base.shape import Shape
from core.commit import Commit
from core.execution import Execution
from ops.audit import MODEL
from ops.audit.findings import CheckedFinding, Reply, collapse_whitespace

REPORT = "AUDIT.md"
TEMPLATE = "report.md.j2"


class ShownFinding(Shape):
    sentence: str
    property: str
    proposed: bool
    quote_file: str
    quote: str


class FileFindings(Shape):
    file: str
    findings: tuple[ShownFinding, ...]


class ReportData(Shape):
    when: str
    commit: str
    model: str
    turns: str
    cost: str
    kept: int
    left_out: int
    by_file: tuple[FileFindings, ...]
    clean: tuple[str, ...]


def kept_of(findings: tuple[CheckedFinding, ...]) -> tuple[CheckedFinding, ...]:
    return tuple(f for f in findings if f.quote_found)


def left_out_of(findings: tuple[CheckedFinding, ...]) -> int:
    return sum(1 for f in findings if not f.quote_found)


def turns_shown(turns: int | None) -> str:
    return "unknown" if turns is None else str(turns)


def cost_shown(cost: float | None) -> str:
    return "unknown" if cost is None else f"${cost:.4f}"


def escape_links(text: str) -> str:
    return text.replace("](", "]\\(")


def shown(f: CheckedFinding) -> ShownFinding:
    return ShownFinding(sentence=escape_links(collapse_whitespace(f.sentence)), property=f.property, proposed=bool(f.new_property),
                        quote_file=f.quote_file, quote=escape_links(collapse_whitespace(f.quote)))


def grouped_by_file(findings: tuple[CheckedFinding, ...]) -> tuple[FileFindings, ...]:
    groups: dict[str, list[ShownFinding]] = {}
    for f in kept_of(findings):
        groups.setdefault(f.file, []).append(shown(f))
    return tuple(FileFindings(file=name, findings=tuple(items)) for name, items in groups.items())


def report_data(findings: tuple[CheckedFinding, ...], reply: Reply, this: Execution) -> ReportData:
    return ReportData(when=this.started.strftime("%d %b %Y, %H:%M ET"), commit=this.head, model=MODEL,
                      turns=turns_shown(reply.turns), cost=cost_shown(reply.cost_usd),
                      kept=len(kept_of(findings)), left_out=left_out_of(findings),
                      by_file=grouped_by_file(findings), clean=reply.value.clean)


def commit_message(findings: tuple[CheckedFinding, ...]) -> Commit:
    kept = kept_of(findings)
    return Commit(type="audit", subject=f"{len(kept)} findings, {left_out_of(findings)} left out, against TRAIL.md",
                  trail=tuple(sorted({f.property for f in kept if not f.new_property})),
                  new=tuple(sorted({f.new_property for f in kept if f.new_property})))
