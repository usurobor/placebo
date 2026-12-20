"""Pure: the code step of eng: a model with read-only tools returns edits to documents or, when the request is failing tests, to code. They stand only if the tests pass on a copy with the edits applied
and, when there is a design, the code meets its budget (`unmet`).
Also which `failed/` and `request/` branches are resolved: a failed one is when the failing test it was opened for is, by name, a test on main; a request branch, when its tip is in main."""
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Self

from core import trail
from core.commit import Commit, CommitType, Subject, to_text as message_of, why_not_a_message
from legacy import edits
from legacy.edits import Edit
from legacy.shapes import Shape, Text, wire_of
from legacy.step import Accepted, Meta, Rejected, Settings, Step
from legacy.tree import FileText, Files, TestRunner, Tree
from ops.eng.pure import failures, unmet, within
from ops.eng.shapes import Design


class CodeOutput(Shape):
    type: CommitType
    subject: Subject
    reason: Text
    properties: tuple[Text, ...]
    edits: tuple[Edit, ...]

    @classmethod
    def example(cls) -> Self:
        return cls(type="docs", subject="link the 85% to the report that holds it", reason="The sentence gives 85% with no link to a report that holds it.", properties=("linked",),
                   edits=(Edit(file="FINDINGS.md", old="85% of runs failed.", new="85% of runs failed ([report](trials/s-kinds/ROUND-5.md))."),))


class CodeChecked(Shape):
    files: tuple[FileText, ...]


@dataclass(frozen=True)
class CodeCtx:
    tree: Tree
    fix: bool                       # the request is failing tests: code may change
    tests: TestRunner | None        # runs the tests on a copy with files replaced; None: do not run them
    design: Design | None = None    # when there is one, the edits must also meet its budget


def fix_ok(path: str) -> bool:
    """A fix may change code and operations, never the tests, their fixtures or the evidence."""
    return path.split("/")[0] in ("tools", "ops", "kernel", "legacy", "core") and path != "tools/test_tools.py" and "fixtures" not in path.split("/")


def design_ok(design: Design) -> Callable[[str], bool]:
    """With a design, code may change what it names (touches and delete), never the tests, fixtures, runs, PREDICTIONS files or .github."""
    def ok(path: str) -> bool:
        parts = path.split("/")
        return (within(design.touches + design.delete, path) and path != "tools/test_tools.py"
                and not {"fixtures", "runs", ".github"} & set(parts) and not parts[-1].startswith("PREDICTIONS"))
    return ok


def doc_ok(path: str) -> bool:
    return path.endswith(".md") and path.split("/")[0] not in ("ops", "kernel", "legacy", "core")


def commit_of(out: CodeOutput) -> Commit:
    return Commit(type=out.type, subject=out.subject, body=out.reason.strip(), trail=out.properties)


def verify(out: CodeOutput, ctx: CodeCtx) -> Accepted[CodeChecked] | Rejected:
    """Apply `edits` to the tree, then the tests must pass. With a design, only its touches and delete paths may change (`design_ok`); in fix mode with none, code under tools/ and ops/
    except tools/test_tools.py and fixtures/; otherwise only documents (.md outside ops/). Returns the new text of each file touched."""
    if ctx.design and (outside := sorted({e.file for e in out.edits if not within(ctx.design.touches + ctx.design.delete, e.file)})):
        return Rejected(f"the design lets the code change only {list(ctx.design.touches)}; these edits are outside it: {outside}")
    bad = [p for p in out.properties if p not in trail.properties(ctx.tree.text("TRAIL.md") or "")]
    if bad:
        return Rejected(f"properties not in TRAIL.md: {bad}")
    if broken := why_not_a_message(commit_of(out)):
        return Rejected(f"the commit message breaks the schema: {broken}")
    new = edits.apply(ctx.tree, out.edits, design_ok(ctx.design) if ctx.design else fix_ok if ctx.fix else doc_ok)
    if isinstance(new, Rejected):
        return new
    changed = tuple(FileText(path=p, text=new.text(p) or "") for p in dict.fromkeys(e.file for e in out.edits))
    if ctx.tests is not None:
        result = ctx.tests(changed)
        if result.code:
            return Rejected("tests fail after the edits:\n" + failures(result.text) + own(out))
    if ctx.design and (why := unmet(ctx.design, ctx.tree, new)):
        return Rejected(why + own(out))
    return Accepted(CodeChecked(files=changed))


def own(out: CodeOutput) -> str:
    """The rejected edits, shown back to the model, so that the next round repairs them and does not guess."""
    return "\n\nYour edits were:\n" + json.dumps([e.model_dump() for e in out.edits], indent=1)


def render(out: CodeOutput, checked: CodeChecked, meta: Meta) -> Files:
    return Files(files=checked.files, message=message_of(commit_of(out)))


STEP = Step(
    name="code",
    package="ops.eng.code",
    settings=Settings(model="sonnet", tools=("Read", "Glob", "Grep"), cwd="repo", max_turns=60, files=("TRAIL.md", "CONVENTIONS.md")),
    output=wire_of(CodeOutput, CodeOutput.example(), CodeOutput.model_json_schema),
    checked=CodeChecked, verify=verify, render=render)


class Branch(Shape):
    name: str
    test: str | None      # the first failing test named in the message of the branch's last commit
    merged: bool = False  # the branch's tip is in main


def failing_test(message: str) -> str | None:
    """The first `FAIL <test>` line of a commit message; the hook writes one per failing test. The branch name cannot be used: tools/push.py cuts it at 40 characters and numbers repeats."""
    m = re.search(r"^FAIL (\w+)", message, re.M)
    return m.group(1) if m else None


def resolved(branches: tuple[Branch, ...], main_tests: frozenset[str]) -> tuple[Branch, ...]:
    return tuple(b for b in branches if b.merged or b.test in main_tests)
