#!/usr/bin/env python3
"""Summarise a Promptfoo output file as one workflow notice. No model involved."""
import json, os, pathlib, sys

out, log = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
tail = " / ".join(log.read_text().strip().splitlines()[-4:])[:600] if log.exists() else ""
if not out.exists():
    print(f"::error title=runner::no output file | {tail}"); sys.exit(1)
d = json.loads(out.read_text())
def shape(x, depth=0):
    if isinstance(x, dict):
        return "{" + ", ".join(f"{k}: {shape(v, depth + 1)}" if depth < 3 else k for k, v in list(x.items())[:14]) + "}"
    if isinstance(x, list):
        return f"[{len(x)} x {shape(x[0], depth + 1) if x else ''}]"
    return type(x).__name__
msg = shape(d)[:3500]
print(msg)
if os.environ.get("GITHUB_ACTIONS"):
    print(f"::notice title=runner output shape::{msg}")
    print(f"::notice title=runner log::{tail}")
