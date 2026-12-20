"""Effects: python3 -m kernel list | run <name> [--push REMOTE] [--request TEXT]: find an operation in ops/ and hand it to core."""
import argparse
import sys
from pathlib import Path
from typing import Sequence

from core import execution
from kernel import load

ROOT = Path(__file__).resolve().parent.parent


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="python3 -m kernel")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="the operations that can be run")
    run = sub.add_parser("run", help="run one operation")
    run.add_argument("name")
    run.add_argument("--push", metavar="REMOTE", default=None, help="push what the run commits, and its record, to this git remote; without it nothing is pushed")
    run.add_argument("--request", default="", help="the text that asked for the run")
    return ap


def main(argv: Sequence[str], root: Path = ROOT, package: str = "ops") -> int:
    """0 when the operation returned no reason, 1 otherwise."""
    args = parser().parse_args(argv)
    if args.command == "list":
        print("\n".join(load.names(root, package)))
        return 0
    try:
        operation = load.load(args.name, package)
    except LookupError as e:
        print(f"kernel: {e}", file=sys.stderr)
        return 1
    try:
        outcome = execution.run(operation, name=args.name, root=str(root), runs=f"{package}/{args.name}/runs", request=args.request, remote=args.push)
    except Exception as e:      # only what escaped core itself: the operation's own errors are caught inside the run
        print(f"{args.name}: core failed: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    shown = outcome.shown_reason
    print(f"{args.name}: {'succeeded' if shown is None else f'stopped: {shown}'}; record: {outcome.record_path}")
    return 0 if shown is None else 1


if __name__ == "__main__":      # pragma: no cover  (reached only by running the file as a program; a subprocess test does that, and subprocesses are not measured)
    sys.path.insert(0, str(ROOT))
    sys.exit(main(sys.argv[1:]))
