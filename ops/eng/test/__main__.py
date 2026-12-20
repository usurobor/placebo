"""Effects: python3 -m ops.eng.test --extra FAILURE.md [--runs DIR] [--message FILE]: write a failing test for a failure that a script left in failure.md."""
import sys

from legacy.loop import ROOT
from legacy.operate import operate, parse, read_tree
from legacy.testrun import runner_in
from ops.eng.test.step import STEP, TestCtx

sys.exit(operate(STEP, TestCtx(read_tree(ROOT), runner_in(ROOT)), parse(sys.argv[1:])))
