"""Effects: python3 -m ops.trial.report trials/<name>/runs/<time>: write the run's RESULTS.md and charts again from its records."""
import pathlib
import sys

from ops.trial.run_folder import write_report

write_report(pathlib.Path(sys.argv[1]))
