#!/usr/bin/env python3
"""Rule induction on a grid world. Makes a set of tasks and its answer key. No model involved.

  gen.py SEED N OUTDIR   ->  OUTDIR/TASKS.md and OUTDIR/key.json

Each task shows three before-and-after pairs of an 8x8 grid under one hidden rule, then a fourth grid to advance by one step.
The hidden rule: a cell's next state depends only on its own state and on how many of its neighbours are alive.
Which of the eight surrounding cells count as neighbours, and what a cell beyond the edge counts as, differ from task to task.
A task is kept only when the answer is forced: every one of the 1,280 candidate rules (256 neighbour sets x 5 edge behaviours:
beyond the grid is dead, wraps round, is alive, repeats the edge cell, or mirrors the grid) that fits all three examples gives the same fourth result.
The true rule always uses dead edges or wrapping.
"""
import itertools, json, pathlib, random, sys
N = 8
AROUND = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
NAMED = {"all eight": AROUND, "the four that share an edge": [(-1, 0), (1, 0), (0, -1), (0, 1)],
         "the four diagonal ones": [(-1, -1), (-1, 1), (1, -1), (1, 1)], "left and right only": [(0, -1), (0, 1)],
         "above and below only": [(-1, 0), (1, 0)], "edge-sharing plus two diagonals": [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, 1), (1, -1)]}

EDGES = ("dead", "wrap", "alive", "clamp", "reflect")   # what a cell beyond the grid counts as

def count(g, r, c, nb, edge):
    k = 0
    for dr, dc in nb:
        rr, cc = r + dr, c + dc
        if 0 <= rr < N and 0 <= cc < N: k += g[rr][cc]
        elif edge == "wrap": k += g[rr % N][cc % N]
        elif edge == "alive": k += 1
        elif edge == "clamp": k += g[min(max(rr, 0), N - 1)][min(max(cc, 0), N - 1)]
        elif edge == "reflect": k += g[-rr if rr < 0 else 2 * N - 2 - rr if rr >= N else rr][-cc if cc < 0 else 2 * N - 2 - cc if cc >= N else cc]
    return k

def step(g, nb, wrap, table):
    return [[table[(g[r][c], count(g, r, c, nb, wrap))] for c in range(N)] for r in range(N)]

def fit(examples, nb, wrap):
    """The table a candidate needs to explain the examples, or None when it contradicts one."""
    t = {}
    for a, b in examples:
        for r in range(N):
            for c in range(N):
                key = (a[r][c], count(a, r, c, nb, wrap))
                if t.setdefault(key, b[r][c]) != b[r][c]: return None
    return t

def forced(examples, test, truth):
    """True when every candidate that fits the examples also settles the test, and settles it as the truth does."""
    for mask in range(256):
        nb = [AROUND[i] for i in range(8) if mask >> i & 1]
        for wrap in EDGES:
            t = fit(examples, nb, wrap)
            if t is None: continue
            try: out = step(test, nb, wrap, t)
            except KeyError: return False
            if out != truth: return False
    return True

def make(rng):
    while True:
        name = rng.choice(list(NAMED)); nb = NAMED[name]; wrap = rng.choice(("dead", "wrap"))
        table = {(s, k): rng.randint(0, 1) for s in (0, 1) for k in range(len(nb) + 1)}
        grids = [[[1 if rng.random() < rng.choice((0.35, 0.5)) else 0 for _ in range(N)] for _ in range(N)] for _ in range(4)]
        outs = [step(g, nb, wrap, table) for g in grids]
        dens = [sum(map(sum, o)) / 64 for o in outs]
        if min(dens) < 0.2 or max(dens) > 0.8: continue
        examples = list(zip(grids[:3], outs[:3]))
        if forced(examples, grids[3], outs[3]):
            return dict(neighbours=name, wraps=wrap, examples=examples, test=grids[3], answer=outs[3])

show = lambda g: "\n".join("".join("#" if x else "." for x in row) for row in g)

if __name__ == "__main__":
    seed, n, out = int(sys.argv[1]), int(sys.argv[2]), pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    md = ["# Tasks", "",
          "Each task is a small world on an 8 by 8 grid. `#` is a live cell and `.` is a dead cell.",
          "The world moves in steps by one fixed rule: a cell's next state depends only on its own state and on how many of its neighbours are alive.",
          "Which of the eight surrounding cells count as neighbours, and what happens at the edges of the grid, are part of the rule. The rule differs from task to task.",
          "Each task shows three grids with the grid that follows each, and then a fourth grid. Work out the rule from the three pairs and give the grid that follows the fourth.", "",
          "Write your answers to `answers.json` in this folder: one JSON object that maps the task number to a list of 8 strings of 8 characters, for example `{\"1\": [\"#..#....\", \"........\", ...]}`.", ""]
    key = {}
    for i in range(1, n + 1):
        t = make(rng); md += [f"## Task {i}", ""]
        for j, (a, b) in enumerate(t["examples"], 1):
            md += [f"Pair {j}, before:", "```", show(a), "```", f"Pair {j}, after:", "```", show(b), "```", ""]
        md += ["Fourth grid:", "```", show(t["test"]), "```", ""]
        key[str(i)] = dict(answer=show(t["answer"]).split("\n"), neighbours=t["neighbours"], wraps=t["wraps"])
    (out / "TASKS.md").write_text("\n".join(md)); (out / "key.json").write_text(json.dumps(key, indent=1))
    print(n, "tasks;", [(v["neighbours"], v["wraps"]) for v in key.values()])
