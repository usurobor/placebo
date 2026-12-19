"""python3 -m ops.core.reproduce --extra FAILURE.md [--runs DIR] [--message FILE]: write a failing test for a failure that a script left in failure.md."""
import pathlib
import sys

from ops.core.loop import ROOT
from ops.core.operate import operate, parse
from ops.core.reproduce.step import STEP, ReproduceCtx
from ops.core.testrun import runner_in
from ops.core.tree import read_tree

sys.exit(operate(STEP, ReproduceCtx(read_tree(ROOT), runner_in(ROOT)), parse(sys.argv[1:]), pathlib.Path(__file__).parent))
