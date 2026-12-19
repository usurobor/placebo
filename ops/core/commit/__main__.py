"""Effects: python3 -m ops.core.commit --type T [--scope S] --subject TEXT [--body TEXT] [--trail P]... : print a conforming commit message; for workflows, which compose none by hand."""
import argparse
import pathlib
import sys

from ops.core.commit.pure import parse, render
from ops.core.commit.read import known
from ops.core.commit.shapes import Commit
from ops.core.step import Rejected

ap = argparse.ArgumentParser()
ap.add_argument("--type", required=True)
ap.add_argument("--scope")
ap.add_argument("--subject", required=True)
ap.add_argument("--body", default="")
ap.add_argument("--trail", action="append", default=[])
a = ap.parse_args()
text = render(Commit(type=a.type, scope=a.scope, subject=a.subject, body=a.body, trail=tuple(a.trail)))
r = parse(text, known(pathlib.Path(__file__).resolve().parents[3]))
if isinstance(r, Rejected):
    sys.exit(r.reason)
sys.stdout.write(text)
