"""python3 -m ops.code [--fix] [--extra FILE] [--runs DIR] [--message FILE]: do what ops/code/REQUEST.md asks, or with --fix and the failing tests in --extra, repair the code."""
import dataclasses
import pathlib
import sys

from ops.code.step import STEP, CodeCtx
from ops.core import trail
from ops.core.loop import ROOT
from ops.core.operate import operate, parse
from ops.core.testrun import runner_in
from ops.core.tree import read_tree

args = parse(sys.argv[1:], fix=True)
tree = read_tree(ROOT)
step = dataclasses.replace(STEP, settings=dataclasses.replace(STEP.settings, files=("TRAIL.md",))) if args.fix else STEP     # a fix is asked for in --extra
sys.exit(operate(step, CodeCtx(trail.words(tree.text("TRAIL.md") or ""), tree, args.fix, runner_in(ROOT)), args, pathlib.Path(__file__).parent))
