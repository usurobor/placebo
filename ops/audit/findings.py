"""Pure: what an audit's findings are, which of them are refused, which quotations are in the file named, and the report and commit message made from them."""
import posixpath
import re
from typing import Self

from core import trail
from core.commit import Commit, render
from core.shape import Shape, Text
from core.tree import FileText, Tree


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


class CheckedFinding(Finding):
    found: bool


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def quote_found(tree: Tree, f: Finding) -> bool:
    path = posixpath.normpath(f.quote_file)
    text = None if path.startswith("/") or path.startswith("..") else tree.text(path)
    return text is not None and squash(f.quote) in squash(text)


def problem(out: AuditOutput, tree: Tree) -> str | None:
    """Why the whole output is refused: a finding names a file that is not in the repository, or a property that is neither a row of TRAIL.md nor declared as new. None when it is accepted."""
    known = trail.properties(tree.text("TRAIL.md") or "")
    for f in out.findings:
        path = posixpath.normpath(f.file)
        if path.startswith(("/", "..")) or tree.text(path) is None:
            return f"file {f.file!r} is not a file of the repository, written from its root"
        if f.new_property is not None and (f.new_property != f.property or f.new_property in known):
            return f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of TRAIL.md"
        if f.new_property is None and f.property not in known:
            return f"property {f.property!r} is not a row of TRAIL.md and is not declared in new_property"
    return None


def marked(out: AuditOutput, tree: Tree) -> tuple[CheckedFinding, ...]:
    """Each finding with whether its quotation is in the file it names."""
    return tuple(CheckedFinding(**f.model_dump(), found=quote_found(tree, f)) for f in out.findings)


def escaped(text: str) -> str:
    return text.replace("](", "]" + chr(92) + "(")      # a quoted link must not become a link in AUDIT.md


def report(out: AuditOutput, checked: tuple[CheckedFinding, ...], when: str, commit: str, model: str, turns: int | None, cost: float | None) -> FileText:
    """AUDIT.md. A found quotation does not verify a finding, and the report says only that the quotation was found."""
    good = [f for f in checked if f.found]
    head = (f"# Audit\n\nRun {when} on commit `{commit}` by one fresh copy of `{model}` with read-only tools, "
            f"from the instructions in `ops/audit/instruction.md`. Turns: {'unknown' if turns is None else turns}. Cost: {'unknown' if cost is None else f'${cost}'}. "
            f"Findings: {len(good)} whose quotation was found in the file named, {len(checked) - len(good)} left out because it was not.\n\n"
            "Each run replaces this file; earlier audits are in its history. This file is written by a script from the model's answer, which is kept in the run's record.\n")
    body = []
    for file in dict.fromkeys(f.file for f in good):
        body.append(f"\n## `{file}`\n")
        for f in (f for f in good if f.file == file):
            body.append(f"- {escaped(f.sentence)}\n  - Property: **{f.property}**{' (proposed new)' if f.new_property else ''}\n"
                        f"  - Evidence, in `{f.quote_file}`: \"{escaped(f.quote)}\"")
    if out.clean:
        body.append("\n## Nothing wrong\n\n" + ", ".join(f"`{x}`" for x in out.clean))
    return FileText(path="AUDIT.md", text=head + "\n".join(body) + "\n")


def message(checked: tuple[CheckedFinding, ...]) -> str:
    good = [f for f in checked if f.found]
    news = sorted({f.new_property for f in good if f.new_property})
    return render(Commit(type="audit", subject=f"{len(good)} findings, {len(checked) - len(good)} left out, against TRAIL.md",
                         trail=tuple(f.property for f in good if not f.new_property), new=tuple(news)))
