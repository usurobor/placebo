"""Effects: python3 -m kernel.commit check FILE: refuse a commit message that breaks the schema (git's commit-msg hook). python3 -m kernel.commit render --type T [--scope S] --subject TEXT
[--body TEXT] [--trail P]...: print a conforming message, for workflows, which compose none by hand."""
import argparse
import pathlib
import sys

from kernel.commit.pure import example, parse, render
from kernel.commit.read import known
from kernel.commit.shapes import Commit
from legacy.step import Rejected

ROOT = pathlib.Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest="cmd", required=True)
sub.add_parser("check").add_argument("file")
r = sub.add_parser("render")
for flag in ("type", "subject"):
    r.add_argument("--" + flag, required=True)
r.add_argument("--scope")
r.add_argument("--body", default="")
r.add_argument("--trail", action="append", default=[])
a = ap.parse_args()
if a.cmd == "check":
    text = "\n".join(l for l in pathlib.Path(a.file).read_text().splitlines() if not l.startswith("#"))      # git's own comment lines
    if isinstance(bad := parse(text, known(ROOT)), Rejected):
        sys.exit(f"commit refused:\n{bad.reason}\nA valid message:\n\n{example()}\nThe types and what each means: kernel/commit/shapes.py")
else:
    text = render(Commit(type=a.type, scope=a.scope, subject=a.subject, body=a.body, trail=tuple(a.trail)))
    if isinstance(bad := parse(text, known(ROOT)), Rejected):
        sys.exit(bad.reason)
    sys.stdout.write(text)
