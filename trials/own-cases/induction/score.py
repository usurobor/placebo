import json, sys
key = json.load(open(sys.argv[1]))
try: ans = json.load(open(sys.argv[2]))
except Exception as e: print("0/%d no answers: %s" % (len(key), e)); sys.exit()
ok, notes = 0, []
for i, v in key.items():
    a = ans.get(i); a = a.split("\n") if isinstance(a, str) else a
    good = a == v["answer"]; ok += good
    if not good:
        wrong = sum(x != y for ra, rv in zip(a or [], v["answer"]) for x, y in zip(ra, rv)) if a and len(a) == 8 and all(len(r) == 8 for r in a) else "malformed"
        notes.append(f"{i}: {wrong} cells off ({v['neighbours']}, {v['wraps']} edges)")
print(f"{ok}/{len(key)}", "; ".join(notes))
