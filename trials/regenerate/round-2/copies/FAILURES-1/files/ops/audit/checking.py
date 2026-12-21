"""Which findings quote their file truly."""
from collections.abc import Mapping

from ops.audit.shapes import Checked, Finding


def get_checked(findings: tuple[Finding, ...], files: Mapping[str, str]) -> Checked:
    kept = tuple(f for f in findings if f.quote in files[f.quote_file])
    return Checked(kept=kept, left_out=len(findings) - len(kept))
