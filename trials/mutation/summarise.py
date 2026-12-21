"""Reads `mutmut results --all true` and prints the counts, the score and every surviving mutant with its change. Run in the folder that holds `mutants/`."""
import collections
import subprocess
import sys


def mutmut(*a: str) -> str:
    r = subprocess.run(["mutmut", *a], capture_output=True, text=True)
    return r.stdout + r.stderr


rows = [ln.strip() for ln in mutmut("results", "--all", "true").splitlines() if ": " in ln and "__mutmut_" in ln]
status = {ln.rsplit(": ", 1)[0].strip(): ln.rsplit(": ", 1)[1].strip() for ln in rows}
counts = collections.Counter(status.values())
print("== COUNTS ==")
for k, v in sorted(counts.items()):
    print(f"{k}: {v}")
total = len(status)
killed = counts.get("killed", 0)
judged = total - counts.get("no tests", 0) - counts.get("skipped", 0)
print(f"total: {total}")
print(f"score (killed / all): {100 * killed / total:.1f}%" if total else "no mutants")
print(f"score (killed / covered): {100 * killed / judged:.1f}%" if judged else "")
print("== SURVIVORS ==")
for name, st in sorted(status.items()):
    if st in ("survived", "timeout", "suspicious"):
        print(f"--- {name} [{st}]")
        print(mutmut("show", name))
sys.stdout.flush()
