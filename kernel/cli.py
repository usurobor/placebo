"""Effects: the command-line kernel. python3 -m kernel.cli [--push REMOTE] | list: it builds the environment, wakes the machine on the local repository and prints one line for each request it answered. Nothing is pulled or pushed unless a remote is named."""
import argparse
import sys
from pathlib import Path
from collections.abc import Sequence

from core import start
from kernel import launch, load

ROOT = Path(__file__).resolve().parent.parent


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="python3 -m kernel.cli")
    ap.add_argument("--push", metavar="REMOTE", default=None, help="pull from and push to this git remote; without it the machine does neither")
    ap.add_argument("command", nargs="?", choices=["list"], help="`list` names the operations that can be run; without it the machine is woken")
    return ap


def main(argv: Sequence[str], root: Path = ROOT, package: str = "ops") -> int:
    """0 when no request was pending or every request was answered, 1 otherwise."""
    args = parser().parse_args(argv)
    if args.command == "list":
        print("\n".join(load.names(root, package)))
        return 0
    return launch.say(launch.wake(start.Environment(root=str(root), remote=args.push, operations=package)))


if __name__ == "__main__":      # pragma: no cover  (reached only by running the file as a program; a subprocess test does that, and subprocesses are not measured)
    sys.path.insert(0, str(ROOT))
    sys.exit(main(sys.argv[1:]))
