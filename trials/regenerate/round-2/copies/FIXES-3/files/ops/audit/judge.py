"""The step that looks for each quotation in its file."""
from core.execution import Execution
from ops.audit.shapes import Asked, Finding, Judged


def get_judged(this: Execution, asked: Asked) -> Judged:
    """The findings whose quotation is found in its file are kept; the others are counted."""
    kept = tuple(f for f in asked.reply.findings if is_quoted(this.files, f))
    return Judged(asked=asked, kept=kept, left_out=len(asked.reply.findings) - len(kept))


def is_quoted(files: dict[str, str], finding: Finding) -> bool:
    return finding.quote in files[finding.quote_file]
