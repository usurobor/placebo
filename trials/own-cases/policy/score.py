import json, sys
key = json.load(open(sys.argv[1]))
try: ans = json.load(open(sys.argv[2]))
except Exception as e: print("0/%d no answers: %s" % (len(key), e)); sys.exit()
ok, notes = 0, []
for i, v in key.items():
    try: good = abs(float(ans.get(i)) - float(v["amount"])) < 0.005
    except Exception: good = False
    ok += good
    if not good: notes.append(f"{i}: got {ans.get(i)} want {v['amount']}")
print(f"{ok}/{len(key)}", "; ".join(notes))
