"""Pure: which findings of a reply stand, and what the proposed properties are."""
from collections.abc import Mapping

from ops.audit.shapes import Finding


def _quotation_is_found(finding: Finding, files: Mapping[str, str]) -> bool:
    return finding.quote != "" and finding.quote in files[finding.quote_file]


def get_kept(findings: tuple[Finding, ...], files: Mapping[str, str]) -> tuple[Finding, ...]:
    """The findings whose quotation is found in the file it is quoted from."""
    return tuple(f for f in findings if _quotation_is_found(f, files))
