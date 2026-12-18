"""Each computed verdict must agree with its truth: solver-wrong means truth == key, key-wrong means truth == the solver's answer."""
import json
from labels import LABELS
t, w = json.load(open('truths.json')), json.load(open('wrongs.json'))
for k, v in t.items():
    kind = LABELS[int(k)][0]
    if kind == 'solver-wrong': assert v == w[int(k)]['key'], k
    if kind == 'key-wrong':    assert v == w[int(k)]['ans'], k
print('verdicts agree with computed truths:', sum(LABELS[int(k)][0] in ('solver-wrong', 'key-wrong') for k in t))
