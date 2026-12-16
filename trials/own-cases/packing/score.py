import json, sys
key = json.load(open(sys.argv[1])); C = 1000
try: ans = json.load(open(sys.argv[2]))
except Exception as e: print("0/%d no answers: %s" % (len(key), e)); sys.exit()
ok, notes = 0, []
for t, v in key.items():
    bins = ans.get(t); items = v["items"]
    try:
        flat = sorted(i for b in bins for i in b)
        legal = flat == list(range(1, len(items) + 1)) and all(sum(items[i - 1] for i in b) <= C for b in bins)
    except Exception: legal = False
    if not legal: notes.append(f"{t}: not a legal packing"); continue
    if len(bins) == v["minimum"]: ok += 1
    else: notes.append(f"{t}: {len(bins)} bins, minimum {v['minimum']}")
print(f"{ok}/{len(key)}", "; ".join(notes))
