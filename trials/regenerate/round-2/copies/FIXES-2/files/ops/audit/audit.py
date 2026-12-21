"""The audit: the findings whose quotation is in its file, and how many were not."""
from collections.abc import Mapping

from core.execution import Execution

from ops.audit.shapes import Audit, Finding, Heard


def get_audit(this: Execution, heard: Heard) -> Audit:
    found = tuple(f for f in heard.reply.findings if _is_quoted(this.files, f))
    return Audit(kept=found, left_out=len(heard.reply.findings) - len(found), clean=heard.reply.clean,
                 turns=heard.turns, cost_usd=heard.cost_usd, models=heard.models)


def _is_quoted(files: Mapping[str, str], finding: Finding) -> bool:
    return finding.quote in files[finding.quote_file]
