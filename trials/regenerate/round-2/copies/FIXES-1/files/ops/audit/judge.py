"""Looking for each quotation in the file it is quoted from."""
from collections.abc import Mapping

from ops.audit.shapes import Finding, Reply, Verdict


def get_verdict(files: Mapping[str, str], reply: Reply) -> Verdict:
    return Verdict(kept=tuple(f for f in reply.findings if _is_quoted(files, f)),
                   left_out=tuple(f for f in reply.findings if not _is_quoted(files, f)))


def _is_quoted(files: Mapping[str, str], finding: Finding) -> bool:
    return finding.quote in files[finding.quote_file]
