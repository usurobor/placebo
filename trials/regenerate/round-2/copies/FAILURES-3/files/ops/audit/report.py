"""Pure: the audit's report as data, and its text: a template rendered from that data."""
from core import template
from core.commit import Commit
from ops.audit.shapes import Asked, FileGroup, Finding, FindingView, Report


def _view(finding: Finding, properties: frozenset[str]) -> FindingView:
    return FindingView(sentence=finding.sentence, property=finding.property, proposed=finding.property not in properties,
                       quote_file=finding.quote_file, quote=finding.quote)


def _groups(kept: tuple[Finding, ...], properties: frozenset[str]) -> tuple[FileGroup, ...]:
    return tuple(FileGroup(file=file, findings=tuple(_view(f, properties) for f in kept if f.file == file))
                 for file in sorted({f.file for f in kept}))


def get_report(asked: Asked, kept: tuple[Finding, ...], properties: frozenset[str], when: str, commit: str) -> Report:
    return Report(when=when, commit=commit, model=", ".join(asked.models) or "unknown model",
                  turns="unknown" if asked.turns is None else str(asked.turns),
                  cost="unknown" if asked.cost_usd is None else f"${asked.cost_usd:.2f}",
                  kept=len(kept), left_out=len(asked.reply.findings) - len(kept),
                  by_file=_groups(kept, properties), clean=tuple(sorted(set(asked.reply.clean))))


def get_message(report: Report, kept: tuple[Finding, ...], properties: frozenset[str]) -> Commit:
    """The commit message: how many findings were kept and how many left out, with the properties they name."""
    return Commit(type="audit", subject=f"{report.kept} findings kept, {report.left_out} left out",
                  trail=tuple(sorted({f.property for f in kept if f.property in properties})),
                  new=tuple(sorted({f.property for f in kept if f.property not in properties})))


def get_text(report: Report, template_text: str) -> str:
    return template.render(template_text, report)
