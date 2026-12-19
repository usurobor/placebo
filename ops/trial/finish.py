"""Effects: finish what a trial left unfinished, from the repository alone: for each run folder with records and no report, interpret it if that was never tried, then write its report.
Every action is safe to repeat: a finished folder is not listed, and a recorded failed interpretation is not tried again."""
import pathlib

from ops.core.loop import ROOT
from ops.core.model import Model
from ops.core.operate import read_tree
from ops.trial.runner import interpret, make_report
from ops.trial.unfinished import interpretation_tried, unfinished


def finish(root: pathlib.Path = ROOT, model: Model | None = None) -> int:
    """One line per unfinished folder. Returns 0, or 1 when a report could not be written."""
    tree = read_tree(root)
    bad = 0
    for folder in unfinished(tree):
        run = root / folder
        tried = interpretation_tried(tree, folder)
        if not tried:
            interpret(run.parent.parent, run, model)
        wrote = make_report(run)
        bad += not wrote
        print(f"{folder}: {'interpretation already tried' if tried else 'interpreted'}; " + ("report written" if wrote else "report failed, see failure.md"), flush=True)
    return int(bool(bad))
