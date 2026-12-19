"""The audit step: a model with read-only tools checks the repository against TRAIL.md and returns findings; a finding stands only when its quote is in the file it names."""
import posixpath
import re
from dataclasses import dataclass
from typing import Annotated, Self

from pydantic import Field

from ops.core.operate import Files
from ops.core.shapes import Shape, Text, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step, instruction
from ops.core.tree import FileText, Tree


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
    numbers_checked: Annotated[int, Field(ge=0)]

    @classmethod
    def example(cls) -> Self:
        return cls(findings=(Finding(file="README.md", property="linked", sentence="The figure 85% is linked to reports that do not contain it.",
                                     quote="85% of runs", quote_file="FINDINGS.md"),),
                   clean=("GLOSSARY.md",), numbers_checked=12)


class CheckedFinding(Finding):
    found: bool


class AuditChecked(Shape):
    findings: tuple[CheckedFinding, ...]


@dataclass(frozen=True)
class AuditCtx:
    trail: frozenset[str]          # the properties of TRAIL.md
    tree: Tree


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def quote_found(tree: Tree, f: Finding) -> bool:
    path = posixpath.normpath(f.quote_file)
    text = None if path.startswith("/") or path.startswith("..") else tree.text(path)
    return text is not None and squash(f.quote) in squash(text)


def verify(out: AuditOutput, ctx: AuditCtx) -> Accepted[AuditChecked] | Rejected:
    """Reject the whole output if a property is neither a row of TRAIL.md nor declared as new. Mark each finding's quote found or not."""
    for f in out.findings:
        if f.new_property is not None and (f.new_property != f.property or f.new_property in ctx.trail):
            return Rejected(f"new_property {f.new_property!r} must equal property {f.property!r} and not be a row of TRAIL.md")
        if f.new_property is None and f.property not in ctx.trail:
            return Rejected(f"property {f.property!r} is not a row of TRAIL.md and is not declared in new_property")
    return Accepted(AuditChecked(findings=tuple(CheckedFinding(**f.model_dump(), found=quote_found(ctx.tree, f)) for f in out.findings)))


def render(out: AuditOutput, checked: AuditChecked, meta: Meta) -> Files:
    fs = checked.findings
    good = [f for f in fs if f.found]
    news = sorted({f.new_property for f in good if f.new_property})
    head = (f"# Audit\n\nRun {meta.when} on commit `{meta.commit}` by one fresh copy of `{meta.model}` with read-only tools, "
            f"from the instructions in `ops/audit/instruction.md`. Turns: {meta.turns}. Cost: ${meta.cost}. "
            f"Findings: {len(good)} verified, {len(fs) - len(good)} unverified (quote not found in its file, left out below). "
            f"Numbers checked: {out.numbers_checked}.\n\n"
            "Each run replaces this file; earlier audits are in its history. This file is written by a script from the stored JSON.\n")
    body = []
    for file in dict.fromkeys(f.file for f in good):
        body.append(f"\n## `{file}`\n")
        for f in (f for f in good if f.file == file):
            body.append(f"- {f.sentence}\n  - Property: **{f.property}**{' (proposed new)' if f.new_property else ''}\n"
                        f"  - Evidence, in `{f.quote_file}`: \"{f.quote}\"")
    if out.clean:
        body.append("\n## Nothing wrong\n\n" + ", ".join(f"`{x}`" for x in out.clean))
    msg = f"Audit against TRAIL.md: {len(good)} findings, {len(fs) - len(good)} unverified\n\n"
    msg += "".join(f"Trail: {f.property}\n" for f in good if not f.new_property)
    msg += "".join(f"New: {w}\n" for w in news)
    return Files(files=(FileText(path="AUDIT.md", text=head + "\n".join(body) + "\n"),), message=msg)


STEP = Step(
    name="audit",
    instruction=instruction("ops.audit"),
    settings=Settings(model="sonnet", tools=("Read", "Glob", "Grep"), cwd="repo", max_turns=110, files=("TRAIL.md",)),
    output=wire_of(AuditOutput, AuditOutput.example(), AuditOutput.model_json_schema),
    checked=AuditChecked, verify=verify, render=render)
