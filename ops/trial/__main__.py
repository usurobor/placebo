"""Effects: python3 -m ops.trial trials/<name> [--repeats N] [--model M] [--arms a,b] [--tasks x,y] [--dry-run] [--out DIR] [--no-interpret]: run one trial (see ops/trial/runner.py).
python3 -m ops.trial --pending: finish every run folder that has records and no report (see ops/trial/finish.py)."""
import sys

from ops.trial.finish import finish
from ops.trial.runner import main

sys.exit(finish() if sys.argv[1:] == ["--pending"] else main(sys.argv[1:]))
