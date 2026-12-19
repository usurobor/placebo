"""Pure: the design step of eng: a model with read tools, asked first how the language or the field usually does this, returns the design that the tests and the code are derived from."""
from dataclasses import dataclass

from ops.core.commit.pure import render as message_of
from ops.core.commit.shapes import Commit
from ops.core.shapes import Shape, wire_of
from ops.core.step import Accepted, Meta, Rejected, Settings, Step
from ops.core.tree import FileText, Files
from ops.eng.shapes import Design, DesignRecord


@dataclass(frozen=True)
class DesignCtx:
    name: str      # the request's short name: the folder of its records
    n: int = 1     # 1: the design; 2 or more: the design asked again after the code could not meet it


class DesignChecked(Shape):
    name: str
    n: int
    design: Design


def verify(out: Design, ctx: DesignCtx) -> Accepted[DesignChecked] | Rejected:
    ids = [b.id for b in out.behaviours]
    if dup := sorted({i for i in ids if ids.count(i) > 1}):
        return Rejected(f"behaviour ids must be unique; repeated: {dup}")
    return Accepted(DesignChecked(name=ctx.name, n=ctx.n, design=out))


def render(out: Design, checked: DesignChecked, meta: Meta) -> Files:
    record = DesignRecord(model=meta.model, design=out)
    return Files(files=(FileText(path=f"ops/eng/runs/{checked.name}/" + ("design.json" if checked.n == 1 else f"design-{checked.n}.json"), text=record.model_dump_json(indent=1) + "\n"),),
                 message=message_of(Commit(type="chore", scope="eng", subject=(f"design of request {checked.name}" if checked.n == 1 else f"design {checked.n} of request {checked.name}")[:60].rstrip(" -."),
                                           body=f"Behaviours: {', '.join(b.id for b in out.behaviours)}.\n\nWritten by {meta.model}; the standard way, in its words: {out.standard_way}")))


STEP = Step(
    name="design",
    package="ops.eng.design",
    settings=Settings(model="opus", tools=("Read", "Glob", "Grep"), cwd="repo", max_turns=40, files=("TRAIL.md", "ops/eng/CONVENTIONS.md")),
    output=wire_of(Design, Design.example(), Design.model_json_schema),
    checked=DesignChecked, verify=verify, render=render)
