"""Pure: the text of AUDIT.md and the commit message that says what was found."""
from typing import Protocol

from core import execution
from core.commit import Commit
from ops.audit import MODEL
from ops.audit.findings import AuditOutput, CheckedFinding


class Answered(Protocol):
    """What the report needs of the model's answer: its value, and the turns and cost that made it."""
    @property
    def value(self) -> AuditOutput: ...
    @property
    def turns(self) -> int | None: ...
    @property
    def cost_usd(self) -> float | None: ...


def text(checked_findings: tuple[CheckedFinding, ...], answer: Answered, this: execution.Execution) -> str:
    """The text of AUDIT.md. A found quotation does not verify a finding, and the report says only that the quotation was found."""
    good = [f for f in checked_findings if f.quote_found]
    cost = None if answer.cost_usd is None else round(answer.cost_usd, 4)
    head = (f"# Audit\n\nRun {this.started.strftime('%d %b %Y, %H:%M ET')} on commit `{this.head}` by one fresh copy of `{MODEL}` with read-only tools, "
            f"from its own instruction file. Turns: {'unknown' if answer.turns is None else answer.turns}. Cost: {'unknown' if cost is None else f'${cost}'}. "
            f"Findings: {len(good)} whose quotation was found in the file named, {len(checked_findings) - len(good)} left out because it was not.\n\n"
            "Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.\n")
    body = []
    for file in dict.fromkeys(f.file for f in good):
        body.append(f"\n## `{file}`\n")
        for f in (f for f in good if f.file == file):
            body.append(f"- {escaped(f.sentence)}\n  - Property: **{f.property}**{' (proposed new)' if f.new_property else ''}\n"
                        f"  - Evidence, in `{f.quote_file}`: \"{escaped(f.quote)}\"")
    if answer.value.clean:
        body.append("\n## Nothing wrong\n\n" + ", ".join(f"`{x}`" for x in answer.value.clean))
    return head + "\n".join(body) + "\n"


def escaped(text: str) -> str:
    return text.replace("](", "]" + chr(92) + "(")      # a quoted link must not become a link in AUDIT.md


def commit_message(checked_findings: tuple[CheckedFinding, ...]) -> Commit:
    good = [f for f in checked_findings if f.quote_found]
    news = sorted({f.new_property for f in good if f.new_property})
    return Commit(type="audit", subject=f"{len(good)} findings, {len(checked_findings) - len(good)} left out, against TRAIL.md",
                  trail=tuple(f.property for f in good if not f.new_property), new=tuple(news))
