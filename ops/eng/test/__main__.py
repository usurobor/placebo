"""Effects: python3 -m ops.eng.test --extra FAILURE.md [--runs DIR] [--message FILE]: write a failing test for a failure that a script left in failure.md."""
import sys

from ops.core.loop import ROOT
from ops.core.operate import operate, parse, read_tree
from ops.core.testrun import runner_in
from ops.eng.test.step import STEP, TestCtx

sys.exit(operate(STEP, TestCtx(read_tree(ROOT), runner_in(ROOT)), parse(sys.argv[1:])))
