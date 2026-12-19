"""The outer layer shared by the operations that write files: parse the command line, run the loop once, write the record, the files and the commit message."""
import argparse
import pathlib
import sys
from typing import Sequence, assert_never

from ops.core.loop import ROOT, now_et, rerender, run
from ops.core.model import Model
from ops.core.shapes import Shape
from ops.core.step import Chk, Ctx, Done, Failed, Out, Step, StepRecord, failure_text
from ops.core.tree import FileText


class Files(Shape):
    """What a file-writing step hands back: the new text of each file, and the commit message."""
    files: tuple[FileText, ...]
    message: str


class Args(Shape):
    extra: str | None
    runs: str | None
    message: str
    rerender: str | None
    fix: bool


def parse(argv: Sequence[str], fix: bool = False) -> Args:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", help="a file whose text is added to the model's input")
    ap.add_argument("--runs", help="the folder for the record (default: runs/<ET time> beside the operation)")
    ap.add_argument("--message", default="/tmp/step-message", help="where to write the commit message")
    ap.add_argument("--rerender", help="render again from a stored record, with no model")
    if fix:
        ap.add_argument("--fix", action="store_true", help="the request is failing tests: code may change")
    a = ap.parse_args(argv)
    return Args(extra=a.extra, runs=a.runs, message=a.message, rerender=a.rerender, fix=bool(getattr(a, "fix", False)))


def operate(step: Step[Out, Ctx, Chk, Files], ctx: Ctx, args: Args, home: pathlib.Path, model: Model | None = None, root: pathlib.Path = ROOT) -> int:
    """Run one operation; `home` is the operation's folder, whose `runs/` takes the record. Returns the exit code."""
    if args.rerender:
        rendered = rerender(step, StepRecord.model_validate_json(pathlib.Path(args.rerender).read_text().splitlines()[0]))
    else:
        outcome = run(step, ctx, pathlib.Path(args.extra).read_text() if args.extra else "", model, root)
        record = outcome.record
        runs = pathlib.Path(args.runs) if args.runs else home / "runs" / now_et().strftime("%Y-%m-%d-%H%M")
        runs.mkdir(parents=True, exist_ok=True)
        (runs / "record.jsonl").write_text(record.model_dump_json(exclude_none=True) + "\n")
        if record.traceback:
            (runs / "failure.md").write_text(failure_text(record))
        match outcome:
            case Failed(_, error):
                print(f"step failed: {error}", file=sys.stderr)
                return 1
            case Done(_, rendered):
                pass
            case _:
                assert_never(outcome)
    for f in rendered.files:
        (root / f.path).parent.mkdir(parents=True, exist_ok=True)
        (root / f.path).write_text(f.text)
    pathlib.Path(args.message).write_text(rendered.message)
    print("wrote", ", ".join(f.path for f in rendered.files) or "nothing")
    return 0
