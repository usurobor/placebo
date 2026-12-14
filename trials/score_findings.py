#!/usr/bin/env python3
"""Score reader answers against a compiled trial. No model involved.

  score_findings.py trials/<leaf>

Answers live in trials/<leaf>/runs/<arm>/<case id>.json as {"verdict", "mechanism", "quote"}.
An answer is correct when its verdict equals the key's and its quote is found on the case's page.
A right verdict with no quote on the page scores nothing: a verdict needs its receipt.
The scorer proves itself on every run: the key's own answers must score full marks and empty answers zero.
"""
import json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "properties"))
import verify

d = pathlib.Path(sys.argv[1])
trial = json.loads((d / "trial.json").read_text())
pages = {}
def on_page(url, quote):
    quote = quote.replace("`", "").replace("*", "")   # readers see the page rendered as markdown; its marks are not page text
    if not quote or len(quote.split()) < 3:
        return False
    key = (url, quote)
    if key not in pages:
        pages[key] = verify.web({"quote": quote, "url": url, "retrieved": "now"})[0] is True
    return pages[key]
def overlap(a, b):          # the two quotes share a run of four words: the reader found the key's sentence
    w = lambda s: "".join(ch.lower() if ch.isalnum() else " " for ch in s).split()
    a, b = w(a), " " + " ".join(w(b)) + " "
    return any(" " + " ".join(a[i:i + 4]) + " " in b for i in range(max(0, len(a) - 3)))
def score(answers):
    rows = []
    for c in trial["cases"]:
        x = answers.get(c["id"]) or {}
        v = x.get("verdict") == c["key"]["verdict"]
        q = on_page(c["url"], x.get("quote", ""))
        rows.append((c["id"], v, q, v and q, bool(x.get("quote")) and overlap(c["key"]["quote"], x["quote"])))
    return rows
n = len(trial["cases"])
full = sum(r[3] for r in score({c["id"]: c["key"] for c in trial["cases"]}))
zero = sum(r[3] for r in score({}))
flip = sum(r[3] for r in score({c["id"]: {"verdict": "pass" if c["key"]["verdict"] == "fail" else "fail",
                                          "quote": c["key"]["quote"]} for c in trial["cases"]}))
proof = f"scorer proof: key {full}/{n}, empty {zero}/{n}, flipped verdicts {flip}/{n}"
print(proof)
ok = full == n and zero == 0 and flip == 0
lines = []
for arm in sorted(p.name for p in (d / "runs").glob("*") if p.is_dir()):
    answers = {}
    for p in (d / "runs" / arm).glob("*.json"):
        try:
            answers[p.stem] = json.loads(p.read_text())
        except ValueError:
            answers[p.stem] = {}
    rows = score(answers)
    print(f"\n{arm}: correct {sum(r[3] for r in rows)}/{n}")
    for cid, v, q, both, same in rows:
        print(f"    {cid:32} verdict {'ok ' if v else 'no '} quote on page {'ok ' if q else 'no '} same sentence as key {'yes' if same else 'no'}")
    lines.append(f"{arm}: correct {sum(r[3] for r in rows)}/{n}, verdict {sum(r[1] for r in rows)}/{n}, "
                 f"quote on page {sum(r[2] for r in rows)}/{n}, key sentence {sum(r[4] for r in rows)}/{n} "
                 f"[{''.join('1' if r[3] else '0' for r in rows)}]")
if os.environ.get("GITHUB_ACTIONS"):
    print(f"::{'notice' if ok else 'error'} title={trial['property']}::{proof} | " + " | ".join(lines))
sys.exit(0 if ok else 1)
