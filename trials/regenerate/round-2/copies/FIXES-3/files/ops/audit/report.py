"""The steps that turn the judged reply into the text of AUDIT.md and into the commit message."""
from core import template
from core.commit import Commit
from core.execution import Execution
from ops.audit.shapes import FileGroup, Finding, Judged, Report, ShownFinding

TEMPLATE = "report.md.j2"
UNKNOWN = "unknown"


def get_report_text(this: Execution, judged: Judged) -> str:
    return template.render(this.own_files[TEMPLATE], get_report(this, judged))


def get_report(this: Execution, judged: Judged) -> Report:
    asked = judged.asked
    return Report(
        when=this.started.strftime("%Y-%m-%d %H:%M %Z"),
        commit=this.head,
        model=", ".join(asked.models) or UNKNOWN,
        turns=UNKNOWN if asked.turns is None else str(asked.turns),
        cost=UNKNOWN if asked.cost_usd is None else f"${asked.cost_usd:.2f}",
        kept=len(judged.kept),
        left_out=judged.left_out,
        by_file=get_groups(judged.kept),
        clean=asked.reply.clean,
    )


def get_groups(kept: tuple[Finding, ...]) -> tuple[FileGroup, ...]:
    return tuple(FileGroup(file=file, findings=tuple(get_shown(f) for f in kept if f.file == file))
                 for file in sorted({f.file for f in kept}))


def get_shown(f: Finding) -> ShownFinding:
    return ShownFinding(sentence=f.sentence, property=f.property, proposed=f.new_property is not None,
                        quote_file=f.quote_file, quote=f.quote)


def get_message(judged: Judged) -> Commit:
    """The commit's message: the counts in its subject, the properties found in its trailers."""
    return Commit(
        type="audit",
        subject=f"{len(judged.kept)} findings kept, {judged.left_out} left out",
        trail=tuple(dict.fromkeys(f.property for f in judged.kept if f.new_property is None)),
        new=tuple(dict.fromkeys(f.property for f in judged.kept if f.new_property is not None)),
    )
