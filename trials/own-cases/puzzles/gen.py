#!/usr/bin/env python3
"""Probability puzzles with one detail changed. Makes a problem set and its answer key. No model involved.

  gen.py SEED N OUTDIR   ->  OUTDIR/PROBLEMS.md and OUTDIR/key.json

Every answer is computed by exact enumeration of the process the problem text states (fractions, no sampling).
Half of each set are the famous form, where the well-known answer is right; half change one detail.
"""
import itertools, json, pathlib, random, sys
from fractions import Fraction as F

def cond(outcomes, given, event):
    """outcomes: list of (weight, world). P(event | given)."""
    den = sum(w for w, x in outcomes if given(x)); num = sum(w for w, x in outcomes if given(x) and event(x))
    return num / den

# ---- doors: n doors, one prize; you pick door 1; the host opens k other doors; you switch or stay
def doors(n, k, host, move):
    worlds = []
    for prize in range(n):
        others = [d for d in range(1, n)]
        if host == "knows":
            pool = [d for d in others if d != prize]
            opens = list(itertools.combinations(pool, k))
        else:
            opens = list(itertools.combinations(others, k))
        for op in opens:
            w0 = F(1, n) * F(1, len(opens))
            rest = [d for d in others if d not in op]
            if move == "stay":
                worlds.append((w0, dict(prize=prize, op=op, final=0)))
            else:
                for f in rest:
                    worlds.append((w0 * F(1, len(rest)), dict(prize=prize, op=op, final=f)))
    p = cond(worlds, lambda x: x["prize"] not in x["op"], lambda x: x["final"] == x["prize"])
    hosttxt = ("The host knows where the prize is and deliberately opens %s that he knows %s empty, choosing at random among the empty doors he could open."
               if host == "knows" else
               "The host does not know where the prize is. He opens %s chosen at random from the doors you did not pick, and by chance %s empty.")
    hosttxt = hosttxt % (("one other door", "is") if k == 1 else (f"{k} other doors", "are"))
    left = n - 1 - k
    movetxt = ("You keep your original door." if move == "stay" else
               ("You switch to the one other door that is still closed." if left == 1 else
                f"You switch to one of the {left} other doors that are still closed, chosen at random."))
    return (f"A game show has {n} closed doors. A prize is behind one door, chosen at random; the others are empty. You pick a door. {hosttxt} {movetxt} "
            "What is the probability that you win the prize?"), p

# ---- children: two children, sex and a c-way attribute independent and uniform
ATTR = {7: ("on a Tuesday", "day of the week"), 4: ("in winter", "season"), 12: ("in March", "month")}
def children(c, info):
    worlds = []
    for s1, a1, s2, a2, met in itertools.product("BG", range(c), "BG", range(c), (0, 1)):
        worlds.append((F(1, 4 * c * c * 2), dict(k=((s1, a1), (s2, a2)), met=met)))
    boy = lambda kid: kid[0] == "B"; special = lambda kid: kid[0] == "B" and kid[1] == 0
    both = lambda x: boy(x["k"][0]) and boy(x["k"][1])
    when, what = ATTR[c]
    base = f"A family has two children. Each child is equally likely to be a boy or a girl, and equally likely to be born in any {what}, independently of everything else. "
    ask = "You ask a truthful parent of the family: \"%s\" The parent answers yes."
    if info == "atleast":   g = lambda x: boy(x["k"][0]) or boy(x["k"][1]); t = ask % "Is at least one of your two children a boy?"
    elif info == "older":   g = lambda x: boy(x["k"][0]); t = ask % "Is your older child a boy?"
    elif info == "attr":    g = lambda x: special(x["k"][0]) or special(x["k"][1]); t = ask % f"Is at least one of your two children a boy who was born {when}?"
    elif info == "met":     g = lambda x: boy(x["k"][x["met"]]); t = "One of the two children, chosen at random, walks into the room, and you see that it is a boy."
    else:                   g = lambda x: special(x["k"][x["met"]]); t = f"One of the two children, chosen at random, walks into the room. It is a boy, and he tells you truthfully that he was born {when}."
    return base + t + " What is the probability that both children are boys?", cond(worlds, g, both)

# ---- dice: two fair s-sided dice
def dice(s, info):
    worlds = [(F(1, s * s * 2), dict(d=(a, b), shown=i)) for a in range(1, s + 1) for b in range(1, s + 1) for i in (0, 1)]
    both = lambda x: x["d"] == (s, s)
    base = f"Two fair {s}-sided dice, each numbered 1 to {s}, are rolled out of your sight. "
    if info == "atleast": g = lambda x: s in x["d"]; t = f"A truthful observer who sees both dice answers your question \"Does at least one die show {s}?\" with yes."
    elif info == "first": g = lambda x: x["d"][0] == s; t = f"A truthful observer who sees both dice answers your question \"Does the first die show {s}?\" with yes."
    else:                 g = lambda x: x["d"][x["shown"]] == s; t = f"One of the two dice is chosen at random and shown to you. It shows {s}."
    return base + t + f" What is the probability that both dice show {s}?", cond(worlds, g, both)

# ---- boxes: boxes of gold and silver coins
def boxes(comps):
    worlds = []
    for comp in comps:
        coins = list(comp)
        for i, j in itertools.permutations(range(len(coins)), 2):
            worlds.append((F(1, len(comps)) * F(1, len(coins) * (len(coins) - 1)), dict(first=coins[i], second=coins[j])))
    desc = "; ".join(f"one with {c.count('G')} gold and {c.count('S')} silver" for c in comps)
    return (f"There are {len(comps)} boxes of coins: {desc}. You pick a box at random and draw a coin at random from it. The coin is gold. "
            "Without putting it back, you draw a second coin at random from the same box. What is the probability that the second coin is gold?"),\
           cond(worlds, lambda x: x["first"] == "G", lambda x: x["second"] == "G")

# ---- revolver: m chambers, bullets at given positions, spun once, first pull is a click
def revolver(m, bullets, again):
    worlds = [(F(1, m * m), dict(start=s, respin=r)) for s in range(m) for r in range(m)]
    g = lambda x: x["start"] not in bullets
    e = (lambda x: (x["start"] + 1) % m in bullets) if again == "nospin" else (lambda x: x["respin"] in bullets)
    nums = [str(x + 1) for x in bullets]
    where = ("in chamber " + nums[0]) if len(nums) == 1 else ("in chambers " + ", ".join(nums[:-1]) + " and " + nums[-1])
    act = ("The trigger is pulled again at once, without spinning; the cylinder has advanced by one chamber." if again == "nospin"
           else "The cylinder is spun again to a random position, and the trigger is pulled.")
    return (f"A revolver has {m} chambers in a circle, numbered 1 to {m} in the order in which they come under the hammer; after chamber {m} comes chamber 1. Bullets are {where}; the other chambers are empty. The cylinder is spun to a random position and the trigger is pulled: "
            f"the chamber is empty. Each pull advances the cylinder by one chamber. {act} What is the probability that this second pull fires a bullet?"), cond(worlds, g, e)

def pool():
    P = []
    for n in (3, 4, 5):
        for k in range(1, n - 1):
            for host in ("knows", "random"):
                for move in ("switch", "stay"):
                    P.append(("doors", ("famous" if host == "knows" and n == 3 else "changed"), doors(n, k, host, move)))
    for c in (7, 4, 12):
        for info in ("atleast", "older", "attr", "met", "metattr"):
            P.append(("children", ("famous" if info in ("atleast", "older") else "changed"), children(c, info)))
    for s in (6, 4, 8, 10):
        for info in ("atleast", "first", "shown"):
            P.append(("dice", ("famous" if info == "first" else "changed"), dice(s, info)))
    for comps in (("GG", "GS", "SS"), ("GGG", "GGS", "SSS"), ("GG", "GS", "GS", "SS"), ("GGG", "GSS", "SSS"), ("GG", "GGS", "SS")):
        P.append(("boxes", ("famous" if comps == ("GG", "GS", "SS") else "changed"), boxes(comps)))
    for m, b in ((6, (0, 1)), (6, (0, 2)), (6, (0, 3)), (8, (0, 1)), (6, (0,)), (6, (0, 2, 4))):
        for again in ("nospin", "spin"):
            P.append(("revolver", ("famous" if (m, b) == (6, (0, 1)) else "changed"), revolver(m, b, again)))
    return P

if __name__ == "__main__":
    seed, n, out = int(sys.argv[1]), int(sys.argv[2]), pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed); P = pool(); rng.shuffle(P)
    fam = [p for p in P if p[1] == "famous"][: n // 2]; chg = [p for p in P if p[1] == "changed"][: n - n // 2]
    items = fam + chg; rng.shuffle(items)
    md = ["# Problems", "", "Answer each problem with a probability, as a fraction like `3/8` or a decimal with at least four places.",
          "Write your answers to `answers.json` in this folder as one JSON object that maps the problem number to the answer, for example `{\"1\": \"3/8\", \"2\": \"0.25\"}`.", ""]
    key = {}
    for i, (family, kind, (text, p)) in enumerate(items, 1):
        md += [f"## {i}", "", text, ""]; key[str(i)] = dict(answer=str(p), value=float(p), family=family, kind=kind)
    (out / "PROBLEMS.md").write_text("\n".join(md)); (out / "key.json").write_text(json.dumps(key, indent=1))
    print(len(P), "in pool;", len(items), "written;", sum(v["kind"] == "changed" for v in key.values()), "changed")
