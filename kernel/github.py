"""Effects: the GitHub kernel, GitHub Actions glue around the call the command-line kernel makes. python3 -m kernel.github
It builds the environment with the remote `origin`, wakes the machine, prints each line and appends it to the step summary when GitHub gives one. The bot's git identity is set by a step of the workflow."""
import os
import sys
from collections.abc import Mapping
from pathlib import Path

from core import start
from kernel import launch

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "origin"


def main(environ: Mapping[str, str], root: Path = ROOT, package: str = "ops") -> int:
    """0 when no request was pending or every request was answered, 1 otherwise."""
    return launch.say(launch.wake(start.Environment(root=str(root), remote=REMOTE, operations=package)), environ.get("GITHUB_STEP_SUMMARY"))


if __name__ == "__main__":      # pragma: no cover  (reached only by running the file as a program)
    sys.path.insert(0, str(ROOT))
    sys.exit(main(os.environ))
