"""Effects: python3 -m ops.trial trials/<name> [--repeats N] [--model M] [--arms a,b] [--tasks x,y] [--dry-run] [--out DIR] [--no-interpret]: run one trial (see ops/trial/runner.py)."""
import sys

from ops.trial.runner import main

sys.exit(main(sys.argv[1:]))
