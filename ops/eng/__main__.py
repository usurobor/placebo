"""Effects: python3 -m ops.eng: drive the request branch that is checked out until it lands or is given up. python3 -m ops.eng --tidy: delete the remote's resolved `failed/` and `request/` branches.
python3 -m ops.eng --fix [--extra FILE] [--runs DIR] [--message FILE]: repair the code, given the failing tests in --extra (the pre-push hook's call)."""
import sys
from dataclasses import replace

from ops.core.loop import ROOT
from ops.core.operate import operate, parse, read_tree
from ops.core.testrun import runner_in
from ops.eng.code.step import STEP, CodeCtx
from ops.eng.drive import drive
from ops.eng.tidy import tidy

if not sys.argv[1:]:
    sys.exit(drive())
if sys.argv[1:] == ["--tidy"]:
    sys.exit(tidy(ROOT))
sys.exit(operate(replace(STEP, settings=replace(STEP.settings, rounds=1)), CodeCtx(read_tree(ROOT), True, runner_in(ROOT)), parse(sys.argv[1:], fix=True)))
