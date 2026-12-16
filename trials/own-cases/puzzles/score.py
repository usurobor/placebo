import json,sys
from fractions import Fraction as F
key=json.load(open(sys.argv[1])); 
try: ans=json.load(open(sys.argv[2]))
except Exception as e: print("no answers:",e); sys.exit()
ok=0; wrong=[]
for i,v in key.items():
    a=str(ans.get(i,"")).strip()
    try: x=float(F(a)) if "/" in a else float(a)
    except Exception: x=None
    good = x is not None and abs(x-v["value"])<1e-3
    ok+=good
    if not good: wrong.append(f'{i}:{v["family"][:3]}/{v["kind"][:3]} got {a} want {v["answer"]}')
print(f"{ok}/{len(key)}", "; ".join(wrong))
