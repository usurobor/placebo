"""Effects: python3 -m ops.audit [--extra FILE] [--runs DIR] [--message FILE]: audit the repository against TRAIL.md."""
import sys

from ops.audit.step import STEP
from ops.core.loop import ROOT
from ops.core.operate import operate, parse, read_tree

sys.exit(operate(STEP, read_tree(ROOT), parse(sys.argv[1:])))
