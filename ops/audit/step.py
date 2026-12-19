"""Pure: the audit step: a model with read-only tools checks the repository against TRAIL.md and returns findings; a finding stands only when its quote is in the file it names."""
import posixpath
import re
from typing import Self

from ops.core import trail
from ops.core.commit.pure import render as message_of
from ops.core.commit.shapes import Commit
from ops.core.shapes import Shape, Text, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step
from ops.core.tree import FileText, Files, Tree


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


class AuditChecked(Shape):
    findings: tuple[CheckedFinding, ...]


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def quote_found(tree: Tree, f: Finding) -> bool:
    path = posixpath.normpath(f.quote_file)
    text = None if path.startswith("/") or path.startswith("..") else tree.text(path)
    return text is not None and squash(f.quote) in squash(text)


def verify(out: AuditOutput, tree: Tree) -> Accepted[AuditChecked] | Rejected:
    """Reject the whole output if a property is neither a row of TRAIL.md nor declared as new. Mark each finding's quote found or not."""
    known = trail.words(tree.text("TRAIL.md") or "")
    for f in out.findings:
        path = posixpath.normpath(f.file)
        if path.startswith(("/", "..")) or tree.text(path) is None:
            return Rejected(f"file {f.file!r} is not a file of the repository, written from its root")
        if f.new_property is not None and (f.new_property != f.property or f.new_property in known):
            return Rejected(f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of TRAIL.md")
        if f.new_property is None and f.property not in known:
            return Rejected(f"property {f.property!r} is not a row of TRAIL.md and is not declared in new_property")
    return Accepted(AuditChecked(findings=tuple(CheckedFinding(**f.model_dump(), found=quote_found(tree, f)) for f in out.findings)))


def render(out: AuditOutput, checked: AuditChecked, meta: Meta) -> Files:
    fs = checked.findings
    good = [f for f in fs if f.found]
    news = sorted({f.new_property for f in good if f.new_property})
    head = (f"# Audit\n\nRun {meta.when} on commit `{meta.commit}` by one fresh copy of `{meta.model}` with read-only tools, "
            f"from the instructions in `ops/audit/instruction.md`. Turns: {meta.turns}. Cost: ${meta.cost}. "
            f"Findings: {len(good)} verified, {len(fs) - len(good)} unverified (quote not found in its file, left out below).\n\n"
            "Each run replaces this file; earlier audits are in its history. This file is written by a script from the stored JSON.\n")
    body = []
    for file in dict.fromkeys(f.file for f in good):
        body.append(f"\n## `{file}`\n")
        for f in (f for f in good if f.file == file):
            body.append(f"- {f.sentence.replace('](', ']' + chr(92) + '(')}\n  - Property: **{f.property}**{' (proposed new)' if f.new_property else ''}\n"
                        f"  - Evidence, in `{f.quote_file}`: \"{f.quote.replace('](', ']' + chr(92) + '(')}\"")
    if out.clean:
        body.append("\n## Nothing wrong\n\n" + ", ".join(f"`{x}`" for x in out.clean))
    msg = Commit(type="audit", subject=f"{len(good)} findings, {len(fs) - len(good)} unverified, against TRAIL.md",
                 trail=tuple(f.property for f in good if not f.new_property), new=tuple(news))
    return Files(files=(FileText(path="AUDIT.md", text=head + "\n".join(body) + "\n"),), message=message_of(msg))


STEP = Step(
    name="audit",
    package="ops.audit",
    settings=Settings(model="sonnet", tools=("Read", "Glob", "Grep"), cwd="repo", max_turns=110, files=("TRAIL.md",)),
    output=wire_of(AuditOutput, AuditOutput.example(), AuditOutput.model_json_schema),
    checked=AuditChecked, verify=verify, render=render)
