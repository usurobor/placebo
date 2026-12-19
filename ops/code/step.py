"""The code step: a model with read-only tools returns edits to documents or, when the request is failing tests, to code. They stand only if the tests pass on a copy with the edits applied."""
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Self

from ops.core import edits
from ops.core.edits import Edit
from ops.core.operate import Files
from ops.core.shapes import Shape, Text, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step, instruction
from ops.core.testrun import TestRunner
from ops.core.tree import FileText, Tree


class CodeOutput(Shape):
    reason: Text
    properties: tuple[Text, ...]
    edits: tuple[Edit, ...]

    @classmethod
    def example(cls) -> Self:
        return cls(reason="The sentence gives 85% with no link to a report that holds it.", properties=("linked",),
                   edits=(Edit(file="FINDINGS.md", old="85% of runs failed.", new="85% of runs failed ([report](trials/s-kinds/ROUND-5.md))."),))


class CodeChecked(Shape):
    files: tuple[FileText, ...]


@dataclass(frozen=True)
class CodeCtx:
    trail: frozenset[str]
    tree: Tree
    fix: bool                       # the request is failing tests: code may change
    tests: TestRunner | None        # runs the tests on a copy with files replaced; None: do not run them


def fix_ok(rel: PurePosixPath) -> bool:
    """A fix may change code and operations, never the tests, their fixtures or the evidence."""
    return rel.parts[0] in ("tools", "ops") and rel != PurePosixPath("tools/test_tools.py") and "fixtures" not in rel.parts


def doc_ok(rel: PurePosixPath) -> bool:
    return rel.suffix == ".md" and rel.parts[0] != "ops"


def verify(out: CodeOutput, ctx: CodeCtx) -> Accepted[CodeChecked] | Rejected:
    """Apply `edits` to the tree, then the tests must pass. In fix mode code under tools/ and ops/ may change except tools/test_tools.py and fixtures/;
    otherwise only documents (.md outside ops/). Returns the new text of each file touched."""
    bad = [p for p in out.properties if p not in ctx.trail]
    if bad:
        return Rejected(f"properties not in TRAIL.md: {bad}")
    new = edits.apply(ctx.tree, out.edits, fix_ok if ctx.fix else doc_ok)
    if isinstance(new, Rejected):
        return new
    changed = tuple(FileText(path=p, text=new.text(p) or "") for p in dict.fromkeys(e.file for e in out.edits))
    if ctx.tests is not None:
        result = ctx.tests(changed)
        if result.code:
            return Rejected("tests fail after the edits:\n" + result.text[-1500:])
    return Accepted(CodeChecked(files=changed))


def render(out: CodeOutput, checked: CodeChecked, meta: Meta) -> Files:
    return Files(files=checked.files, message=out.reason.strip() + "\n\n" + "".join(f"Trail: {p}\n" for p in out.properties))


STEP = Step(
    name="code",
    instruction=instruction("ops.code"),
    settings=Settings(model="sonnet", tools=("Read", "Glob", "Grep"), cwd="repo", max_turns=60, files=("TRAIL.md", "ops/code/REQUEST.md")),
    output=wire_of(CodeOutput, CodeOutput.example(), CodeOutput.model_json_schema),
    checked=CodeChecked, verify=verify, render=render)
