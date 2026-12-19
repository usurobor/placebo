"""Pure: the reproduce step: after a script raised, a model writes a failing test for it. The edits may touch only tools/test_tools.py and fixtures/, and the tests must then fail on a test they added or changed."""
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


class ReproduceOutput(Shape):
    reason: Text
    edits: Annotated[tuple[Edit, ...], Field(min_length=1)]

    @classmethod
    def example(cls) -> Self:
        return cls(reason="The report step raised KeyError on the verdict 'not tested'; the test renders a report with that verdict.",
                   edits=(Edit(file="tools/test_tools.py", old='\n\nif __name__ == "__main__":',
                               new='\n\ndef test_report_renders_a_verdict():\n    assert render({"verdict": "not tested"})\n\nif __name__ == "__main__":'),))


class ReproduceChecked(Shape):
    files: tuple[FileText, ...]
    failing: tuple[str, ...]


@dataclass(frozen=True)
class ReproduceCtx:
    tree: Tree
    tests: TestRunner


def test_ok(path: str) -> bool:
    return path == "tools/test_tools.py" or "fixtures" in path.split("/")[:-1]


def verify(out: ReproduceOutput, ctx: ReproduceCtx) -> Accepted[ReproduceChecked] | Rejected:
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
    return Accepted(ReproduceChecked(files=changed, failing=tuple(failing)))


def render(out: ReproduceOutput, checked: ReproduceChecked, meta: Meta) -> Files:
    return Files(files=checked.files, message=message_of(Commit(type="test", scope="core", subject="a test that fails for a script that raised",
                                                            body=f"Fails: {', '.join(checked.failing)}\n\n{out.reason.strip()}")))


STEP = Step(
    name="reproduce",
    package="ops.core.reproduce",
    settings=Settings(model="sonnet", tools=("Read", "Glob", "Grep"), cwd="repo", max_turns=60),
    output=wire_of(ReproduceOutput, ReproduceOutput.example(), ReproduceOutput.model_json_schema),
    checked=ReproduceChecked, verify=verify, render=render)
