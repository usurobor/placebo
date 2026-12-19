"""Pure: the test step of eng: a model writes failing tests, from a design's behaviours or from the record of a script that raised. The edits may touch only tools/test_tools.py and fixtures/,
the tests must then fail on a test they added or changed, and with a design every behaviour's id must be in the name of a failing test."""
from dataclasses import dataclass
from typing import Annotated, Self

from pydantic import Field

from ops.core import edits
from ops.core.commit.pure import render as message_of
from ops.core.commit.shapes import Commit
from ops.core.edits import FAIL, Edit
from ops.core.shapes import Shape, Text, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step
from ops.core.tree import FileText, Files, TestRunner, Tree
from ops.eng.shapes import Design


class TestOutput(Shape):
    reason: Text
    edits: Annotated[tuple[Edit, ...], Field(min_length=1)]

    @classmethod
    def example(cls) -> Self:
        return cls(reason="The report step raised KeyError on the verdict 'not tested'; the test renders a report with that verdict.",
                   edits=(Edit(file="tools/test_tools.py", old='\n\nif __name__ == "__main__":',
                               new='\n\ndef test_report_renders_a_verdict():\n    assert render({"verdict": "not tested"})\n\nif __name__ == "__main__":'),))


class TestChecked(Shape):
    files: tuple[FileText, ...]
    failing: tuple[str, ...]


@dataclass(frozen=True)
class TestCtx:
    tree: Tree
    tests: TestRunner
    design: Design | None = None      # given: one failing test per behaviour; none: the tests reproduce a failure


def test_ok(path: str) -> bool:
    return path == "tools/test_tools.py" or "fixtures" in path.split("/")[:-1]


def verify(out: TestOutput, ctx: TestCtx) -> Accepted[TestChecked] | Rejected:
    """Apply the edits (tools/test_tools.py and files under fixtures/ only) and run the tests, which must fail with a FAIL line that names a test
    the edits added or changed. A test that passes does not reproduce anything."""
    before = set(edits.test_defs(ctx.tree.text("tools/test_tools.py") or ""))
    new = edits.apply(ctx.tree, out.edits, test_ok, create=True)
    if isinstance(new, Rejected):
        return new
    added = {d.name for d in edits.test_defs(new.text("tools/test_tools.py") or "") if d not in before}
    changed = tuple(FileText(path=p, text=new.text(p) or "") for p in dict.fromkeys(e.file for e in out.edits))
    result = ctx.tests(changed)
    if not result.code:
        return Rejected("the new test does not fail: the tests pass with these edits, so nothing is reproduced")
    failing = sorted(set(FAIL.findall(result.text)) & added)
    if not failing:
        return Rejected(f"the tests fail, but no FAIL line names a test you added or changed (added or changed: {sorted(added) or 'none; does tools/test_tools.py parse?'}):\n" + result.text[-1500:])
    missing = [b.id for b in ctx.design.behaviours if not any(b.id in n for n in failing)] if ctx.design else []
    if missing:
        return Rejected(f"no failing test has the id of these behaviours in its name: {missing}. Failing tests: {failing}")
    return Accepted(TestChecked(files=changed, failing=tuple(failing)))


def render(out: TestOutput, checked: TestChecked, meta: Meta) -> Files:
    return Files(files=checked.files, message=message_of(Commit(type="test", scope="eng", subject="failing tests for what was asked",
                                                            body=f"Fails: {', '.join(checked.failing)}\n\n{out.reason.strip()}")))


STEP = Step(
    name="test",
    package="ops.eng.test",
    settings=Settings(model="sonnet", tools=("Read", "Glob", "Grep"), cwd="repo", max_turns=60, files=("TRAIL.md",)),
    output=wire_of(TestOutput, TestOutput.example(), TestOutput.model_json_schema),
    checked=TestChecked, verify=verify, render=render)
