#!/usr/bin/env python3
"""Queue reader prompts under neutral names and collect the verdicts.

  readers.py queue ITEM FILE...   write /tmp/rq/<id>.md for each file, print the ids
  readers.py collect              copy each /tmp/rq/<id>.json beside its file

A reader gets only /tmp/rq/<id>.md: the file and the item's definition. The
id is random, so the reader cannot tell which arm or turn the file came from.
The map from id to file stays in /tmp/rq_map.json, outside the reader's file.
"""
import json, os, secrets, shutil, subprocess, sys

Q, MAP = "/tmp/rq", "/tmp/rq_map.json"
here = os.path.dirname(os.path.abspath(__file__))

def load():
    return json.load(open(MAP)) if os.path.exists(MAP) else {}

if sys.argv[1] == "queue":
    os.makedirs(Q, exist_ok=True)
    m, item = load(), sys.argv[2]
    for f in sys.argv[3:]:
        i = secrets.token_hex(4)
        p = subprocess.run([sys.executable, os.path.join(here, "score.py"), "prompt", item, f],
                           capture_output=True, text=True, check=True).stdout
        open(f"{Q}/{i}.md", "w").write(p)
        m[i] = {"item": item, "file": os.path.abspath(f)}
        print(i, item, f)
    json.dump(m, open(MAP, "w"), indent=1)
elif sys.argv[1] == "collect":
    for i, e in load().items():
        src = f"{Q}/{i}.json"
        if os.path.exists(src):
            stem = os.path.splitext(e["file"])[0]
            shutil.copy(src, f"{stem}.reader{e['item']}.json")
