"""python3 -m ops.audit [--extra FILE] [--runs DIR] [--message FILE] [--rerender RECORD]: audit the repository against TRAIL.md."""
import pathlib
import sys

from ops.audit.step import STEP, AuditCtx
from ops.core import trail
from ops.core.loop import ROOT
from ops.core.operate import operate, parse
from ops.core.tree import read_tree

tree = read_tree(ROOT)
sys.exit(operate(STEP, AuditCtx(trail.words(tree.text("TRAIL.md") or ""), tree), parse(sys.argv[1:]), pathlib.Path(__file__).parent))
