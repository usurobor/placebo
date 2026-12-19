"""Effects: the outer layer shared by the operations that write files: read the repository, parse the command line, run the loop once, write the record, the files and the commit message."""
import argparse
import pathlib
import sys
from typing import Sequence, assert_never

from ops.core.loop import ROOT, now_et, run
from ops.core.model import Model
from ops.core.shapes import Shape
from ops.core.step import Chk, Ctx, Done, Failed, Out, Step, failure_text
from ops.core.tree import FileText, Files, Tree

SKIP = {".git", "__pycache__", ".mypy_cache"}


def read_tree(root: pathlib.Path) -> Tree:
    out: list[FileText] = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if SKIP & set(rel.parts) or not p.is_file() or p.stat().st_size > 2_000_000:
            continue
        try:
            out.append(FileText(path=rel.as_posix(), text=p.read_text()))
        except UnicodeDecodeError:
            continue
    return Tree(files=tuple(out))


class Args(Shape):
    extra: str | None
    runs: str | None
    message: str
    fix: bool


def parse(argv: Sequence[str], fix: bool = False) -> Args:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", help="a file whose text is added to the model's input")
    ap.add_argument("--runs", help="the folder for the record (default: runs/<ET time> beside the operation)")
    ap.add_argument("--message", default="/tmp/step-message", help="where to write the commit message")
    if fix:
        ap.add_argument("--fix", action="store_true", help="the request is failing tests: code may change")
    a = ap.parse_args(argv)
    return Args(extra=a.extra, runs=a.runs, message=a.message, fix=bool(getattr(a, "fix", False)))


def operate(step: Step[Out, Ctx, Chk, Files], ctx: Ctx, args: Args, model: Model | None = None, root: pathlib.Path = ROOT) -> int:
    """Run one operation; its folder (the step's package) has a `runs/` that takes the record. Returns the exit code."""
    outcome = run(step, ctx, pathlib.Path(args.extra).read_text() if args.extra else "", model, root)
    record = outcome.record
    runs = pathlib.Path(args.runs) if args.runs else root / step.package.replace(".", "/") / "runs" / now_et().strftime("%Y-%m-%d-%H%M")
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
        if f.text:
            (root / f.path).write_text(f.text)
        else:
            (root / f.path).unlink(missing_ok=True)      # empty text: the file is deleted
    pathlib.Path(args.message).write_text(rendered.message)
    print("wrote", ", ".join(f.path for f in rendered.files) or "nothing")
    return 0
