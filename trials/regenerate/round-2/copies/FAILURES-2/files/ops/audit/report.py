"""The data of the report and the message of the commit, from the audit and the findings kept."""
from core.commit import Commit
from core.execution import Execution
from ops.audit.asking import MODEL
from ops.audit.findings import get_groups_by_file, get_proposed_properties
from ops.audit.shapes import Audited, Finding, Report

_NOT_KNOWN = "not known"


def get_report(this: Execution, audited: Audited, kept: tuple[Finding, ...]) -> Report:
    return Report(when=this.started.strftime("%Y-%m-%d %H:%M %Z"), commit=this.head, model=", ".join(audited.models) or MODEL,
                  turns=_NOT_KNOWN if audited.turns is None else str(audited.turns),
                  cost=_NOT_KNOWN if audited.cost_usd is None else f"${audited.cost_usd:.2f}",
                  kept=len(kept), left_out=len(audited.reply.findings) - len(kept),
                  by_file=get_groups_by_file(kept), clean=audited.reply.clean)


def get_message(report: Report, kept: tuple[Finding, ...]) -> Commit:
    return Commit(type="audit", scope="audit", subject=f"report {report.kept} findings kept and {report.left_out} left out",
                  new=get_proposed_properties(kept))
