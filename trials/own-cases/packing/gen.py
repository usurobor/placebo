#!/usr/bin/env python3
"""Bin packing with a known minimum. Makes a set of instances and its key. No model involved.

  gen.py SEED N BINS OUTDIR   ->  OUTDIR/TASKS.md and OUTDIR/key.json

Each instance is built by filling BINS bins exactly, three items to a bin, each item between a quarter and a half of the
capacity. The items are then shuffled. The total size equals BINS times the capacity, so no packing can use fewer than BINS
bins, and the built packing shows that BINS is reachable. The key holds only that number.
"""
import json, pathlib, random, sys
C = 1000

def instance(rng, bins):
    items = []
    for _ in range(bins):
        while True:
            a = rng.randint(380, 490); b = rng.randint(255, (C - a) // 2); c = C - a - b
            if 250 < c < 500: break
        items += [a, b, c]
    rng.shuffle(items); return items

def ffd(items):
    """First fit decreasing: the count a simple rule reaches."""
    free = []
    for x in sorted(items, reverse=True):
        for i, f in enumerate(free):
            if f >= x: free[i] -= x; break
        else: free.append(C - x)
    return len(free)

def exact(items):
    """Reference search: fill each bin exactly, largest item first. Returns a packing with the minimum number of bins."""
    order = sorted(range(len(items)), key=lambda i: -items[i]); used = [False] * len(items); out = []
    def go():
        first = next((i for i in order if not used[i]), None)
        if first is None: return True
        used[first] = True; need = C - items[first]; rest = [i for i in order if not used[i]]
        for p, i in enumerate(rest):
            for j in rest[p + 1:]:
                if items[i] + items[j] == need:
                    used[i] = used[j] = True; out.append([first, i, j])
                    if go(): return True
                    out.pop(); used[i] = used[j] = False
        used[first] = False; return False
    return out if go() else None

if __name__ == "__main__":
    seed, n, bins, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), pathlib.Path(sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    md = ["# Tasks", "", f"Each task is a list of items with sizes. Pack the items into bins of capacity {C}, using as few bins as possible.",
          "Every item goes into exactly one bin, and the sizes in a bin may not add up to more than the capacity.", "",
          "Write your answers to `answers.json` in this folder: one JSON object that maps the task number to a list of bins, each bin a list of item numbers. Items are numbered from 1 in the order given.",
          "For example `{\"1\": [[1, 4, 9], [2, 3], ...]}`.", ""]
    key = {}
    for t in range(1, n + 1):
        items = instance(rng, bins); assert exact(items) is not None
        md += [f"## Task {t}", "", f"{len(items)} items, sizes in order:", "", ", ".join(map(str, items)), ""]
        key[str(t)] = dict(items=items, minimum=bins, simple_rule=ffd(items))
    (out / "TASKS.md").write_text("\n".join(md)); (out / "key.json").write_text(json.dumps(key))
    print(n, "instances;", bins, "bins minimum; a simple rule reaches", [v["simple_rule"] for v in key.values()])
