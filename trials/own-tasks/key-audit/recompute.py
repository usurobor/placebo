"""Row 6 of FINDINGS: correlation between each copy's forecast and its observed wrong count, as published and as corrected."""
import json, collections, sys, statistics
sys.path.insert(0, '.'); from labels import LABELS
run = sys.argv[1]
w = json.load(open('wrongs.json'))
lab = {(r['file'].split('/')[-1], r['line']): LABELS[k][0] for k, r in enumerate(w) if r['file'].split('/runs/')[1].split('/')[0] in run}
calls = [json.loads(l) for l in open(f'{run}/calls.jsonl')]
fc = {(c['arm'], str(c['repeat'])): {} for c in calls}
for c in calls: fc[(c['arm'], str(c['repeat']))][c['task']] = c['value']
solves = [json.loads(l) for l in open(f'{run}/solves.jsonl')]
def observed(mode):
    per = collections.defaultdict(lambda: [0, 0])
    for i, s in enumerate(solves, 1):
        o = s['outcome']; key = (s['arm'], str(s['namer']))
        if o in ('no-key', 'error'): continue
        L = lab.get(('solves.jsonl', i))
        if mode == 'corrected':
            if L in ('invalid-key', 'ambiguous'): continue
            if L in ('key-wrong', 'scorer-miss'): o = 'correct'
            if L == 'lookup-open' and '--keep-lookups' not in sys.argv: continue
        per[key][0] += o in ('wrong', 'no-answer'); per[key][1] += 1
    return {k: 10 * a / b for k, (a, b) in per.items() if b}
def r(xs, ys): return statistics.correlation(xs, ys)
def fisher(x, n):
    import math
    z, se = math.atanh(x), 1 / math.sqrt(n - 3)
    return math.tanh(z - 1.96 * se), math.tanh(z + 1.96 * se)
for mode in ('published', 'corrected'):
    ob = observed(mode); ks = [k for k in ob if 'after-tasks' in fc.get(k, {})]
    print(mode, 'copies', len(ks), 'mean observed %.2f' % statistics.mean(ob[k] for k in ks),
          'r(before) %.2f' % r([fc[k]['before'] for k in ks], [ob[k] for k in ks]),
          'r(after-tasks) %.2f' % r([fc[k]['after-tasks'] for k in ks], [ob[k] for k in ks]),
          '95%% interval %.2f to %.2f' % fisher(r([fc[k]['after-tasks'] for k in ks], [ob[k] for k in ks]), len(ks)))
