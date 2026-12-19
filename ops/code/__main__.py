"""Effects: python3 -m ops.code --tidy: delete the remote's resolved failed/ branches. python3 -m ops.code [--fix] [--extra FILE] [--runs DIR] [--message FILE]: do what ops/code/REQUEST.md asks, or with --fix and the failing tests in --extra, repair the code."""
import dataclasses
import pathlib
import sys

from ops.code.step import STEP, CodeCtx
from ops.code.tidy import tidy
from ops.core import trail
from ops.core.loop import ROOT
from ops.core.operate import operate, parse, read_tree
from ops.core.testrun import runner_in

if sys.argv[1:] == ["--tidy"]:
    sys.exit(tidy(ROOT))
args = parse(sys.argv[1:], fix=True)
tree = read_tree(ROOT)
step = dataclasses.replace(STEP, settings=dataclasses.replace(STEP.settings, files=("TRAIL.md",))) if args.fix else STEP     # a fix is asked for in --extra
sys.exit(operate(step, CodeCtx(trail.words(tree.text("TRAIL.md") or ""), tree, args.fix, runner_in(ROOT)), args, pathlib.Path(__file__).parent))
