"""Every outcome scored 'wrong' in the own-tasks family, with the solver's final answer. Writes wrongs.json.

  python3 -I extract.py <repo root>
"""
import glob, json, pathlib, re, sys
root = pathlib.Path(sys.argv[1])
rows = []
for f in sorted(glob.glob(str(root / 'trials/own-tasks*/runs/*/solves.jsonl'))):
    for i, l in enumerate(open(f), 1):
        d = json.loads(l)
        if d['outcome'] == 'wrong':
            m = re.findall(r"answer\**\s*:\**\s*(.+)", d.get('reply') or '', flags=re.I)
            rows.append(dict(file=str(pathlib.Path(f).relative_to(root)), line=i, arm=d['arm'], namer=d['namer'],
                             task=d['task'], key=d['key'], ans=m[-1].strip() if m else None, prog=d['key_program']))
json.dump(rows, open('wrongs.json', 'w'), indent=1, ensure_ascii=False)
print(len(rows), 'wrong outcomes')
