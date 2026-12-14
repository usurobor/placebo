#!/usr/bin/env python3
"""Score one Promptfoo run. No model involved.

  score_run.py trials/<leaf>        reads out.json and pages/ there

An answer is correct when its verdict equals the test's expected verdict and its quote is found in the page
the model was given. A right verdict with no quote on the page scores nothing: a verdict needs its receipt.
The scorer proves itself first, on every run: for each test, the key's own answer must score 1,
an empty answer 0, and the key's quote under the opposite verdict 0.
"""
import json, os, pathlib, sys

d = pathlib.Path(sys.argv[1])
run = json.loads((d / "out.json").read_text())["results"]
bare = lambda s: "".join(s.replace("`", "").replace("*", "").split()).lower()

def answer(text):
    """The last JSON object in the output that has a verdict."""
    text = text if isinstance(text, str) else json.dumps(text)
    for start in reversed([i for i, ch in enumerate(text) if ch == "{"]):
        for end in [i for i, ch in enumerate(text) if ch == "}" and i > start][::-1]:
            try:
                x = json.loads(text[start:end + 1])
            except ValueError:
                continue
            if isinstance(x, dict) and "verdict" in x:
                return x
    return {}

def score(text, expected, page):
    a = answer(text)
    q = str(a.get("quote", ""))
    verdict = a.get("verdict") == expected
    quoted = len(q.split()) >= 3 and bare(q) in page
    return verdict, quoted

tests = {}
for row in run["results"]:
    t = row["testCase"]
    tests[t["description"]] = (t["vars"]["expected"], t["vars"]["key_quote"], bare((d / "pages" / f"{t['description']}.txt").read_text()))
proof = {"key": 0, "empty": 0, "flipped": 0}
for expected, quote, page in tests.values():
    other = "fail" if expected == "pass" else "pass"
    proof["key"] += all(score(json.dumps({"verdict": expected, "quote": quote}), expected, page))
    proof["empty"] += all(score("", expected, page))
    proof["flipped"] += all(score(json.dumps({"verdict": other, "quote": quote}), expected, page))
n = len(tests)
ok = proof["key"] == n and proof["empty"] == 0 and proof["flipped"] == 0
head = f"scorer proof: key {proof['key']}/{n}, empty {proof['empty']}/{n}, flipped {proof['flipped']}/{n}"

arms = {}
for row in run["results"]:
    arm = run["prompts"][row["promptIdx"]]["label"]
    expected, _, page = tests[row["testCase"]["description"]]
    v, q = score((row.get("response") or {}).get("output", ""), expected, page)
    a = arms.setdefault(arm, [0, 0, 0, 0]); a[0] += 1; a[1] += v; a[2] += q; a[3] += v and q
lines = [f"{arm}: correct {c}/{k}, verdict {v}/{k}, quote on page {q}/{k}" for arm, (k, v, q, c) in arms.items()]
provider = run["results"][0]["provider"].get("id", "?") if run["results"] else "?"
tokens = run["stats"]["tokenUsage"].get("total", 0)
msg = f"{head} | provider {provider}, {len(run['results'])} answers, {tokens} tokens | " + " | ".join(lines)
print(msg.replace(" | ", "\n"))
if os.environ.get("GITHUB_ACTIONS"):
    print(f"::{'notice' if ok else 'error'} title={d.name}::{msg}")
sys.exit(0 if ok else 1)
