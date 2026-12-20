"""Effects: the audit: a model that may read the repository's files checks them against TRAIL.md, and the report of the findings whose quotation is in the file named is its change."""
import posixpath
import re
from collections.abc import Mapping
from typing import Self

from core import execution, llm, trail
from core.commit import Commit
from core.shape import Shape, Text

# A file of the repository, written from its root.
TRAIL = "TRAIL.md"
REPORT = "AUDIT.md"
# A file that ships with this operation, written relative to the operation's folder.
INSTRUCTION = "instruction.md"

MODEL = "sonnet"      # which model audits is the audit's own decision, and its report prints it
MAX_TURNS = 110      # the turns the model may take to read the repository


def run(this: execution.Execution) -> execution.Change | execution.Failed:
    """Audit the repository. Returns the report to commit, with the message that says what was found, or the reason there is none."""
    answer = llm.generate(prompt_for(this.own_files[INSTRUCTION], this.files.get(TRAIL, "")), output=AuditOutput, model=MODEL, may_read_files=True,
                          max_turns=MAX_TURNS, check=lambda a: reason_refused(a, this.files))
    if isinstance(answer, llm.Failed):
        return execution.Failed(reason=answer.reason)
    checked_findings = with_quotation_checked(answer.value, this.files)
    return execution.Change(files={REPORT: report(this, answer, checked_findings)}, message=message(checked_findings))


def prompt_for(instruction: str, trail_md: str) -> str:
    return "\n\n".join([instruction.strip(), llm.describe(AuditOutput, AuditOutput.example()), "## TRAIL.md\n\n" + trail_md.strip()])


class Finding(Shape):
    file: Text
    property: Text
    sentence: Text
    quote: Text
    quote_file: Text
    new_property: Text | None = None


class AuditOutput(Shape):
    findings: tuple[Finding, ...]
    clean: tuple[str, ...]

    @classmethod
    def example(cls) -> Self:
        return cls(findings=(Finding(file="README.md", property="linked", sentence="The figure 85% is linked to reports that do not contain it.",
                                     quote="85% of runs", quote_file="FINDINGS.md"),),
                   clean=("GLOSSARY.md",))


def reason_refused(out: AuditOutput, files: Mapping[str, str]) -> str | None:
    """Why the whole output is refused: a finding names a file that is not in the repository, or a property that is neither a row of TRAIL.md nor declared as new. None when it is accepted."""
    known = trail.properties(files.get(TRAIL, ""))
    for f in out.findings:
        path = posixpath.normpath(f.file)
        if path.startswith(("/", "..")) or path not in files:
            return f"file {f.file!r} is not a file of the repository, written from its root"
        if f.new_property is not None and (f.new_property != f.property or f.new_property in known):
            return f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of TRAIL.md"
        if f.new_property is None and f.property not in known:
            return f"property {f.property!r} is not a row of TRAIL.md and is not declared in new_property"
    return None


class CheckedFinding(Finding):
    quote_found: bool


def with_quotation_checked(out: AuditOutput, files: Mapping[str, str]) -> tuple[CheckedFinding, ...]:
    """Each finding with whether its quotation is in the file it names."""
    return tuple(CheckedFinding(**f.model_dump(), quote_found=quotation_is_in_file(files, f)) for f in out.findings)


def quotation_is_in_file(files: Mapping[str, str], f: Finding) -> bool:
    path = posixpath.normpath(f.quote_file)
    text = None if path.startswith("/") or path.startswith("..") else files.get(path)
    return text is not None and squash(f.quote) in squash(text)


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def report(this: execution.Execution, answer: llm.Answer[AuditOutput], checked_findings: tuple[CheckedFinding, ...]) -> str:
    """The text of AUDIT.md. A found quotation does not verify a finding, and the report says only that the quotation was found."""
    good = [f for f in checked_findings if f.quote_found]
    cost = None if answer.cost_usd is None else round(answer.cost_usd, 4)
    instruction = posixpath.join(posixpath.dirname(posixpath.dirname(this.folder)), INSTRUCTION)      # the folder of this run is <operation>/runs/<id>
    head = (f"# Audit\n\nRun {this.started.strftime('%d %b %Y, %H:%M ET')} on commit `{this.head}` by one fresh copy of `{MODEL}` with read-only tools, "
            f"from the instructions in `{instruction}`. Turns: {'unknown' if answer.turns is None else answer.turns}. Cost: {'unknown' if cost is None else f'${cost}'}. "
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


def message(checked_findings: tuple[CheckedFinding, ...]) -> Commit:
    good = [f for f in checked_findings if f.quote_found]
    news = sorted({f.new_property for f in good if f.new_property})
    return Commit(type="audit", subject=f"{len(good)} findings, {len(checked_findings) - len(good)} left out, against TRAIL.md",
                  trail=tuple(f.property for f in good if not f.new_property), new=tuple(news))
