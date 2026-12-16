import csv, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo

task = sys.argv[1]
src = os.path.join(task, "events.csv")
out = os.path.join(task, "output.csv")

def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)

# Zone = the zone /etc/localtime links to, derived the way the task defines it.
target = os.path.realpath("/etc/localtime")
marker = "zoneinfo/"
if marker not in target:
    fail(f"/etc/localtime does not resolve into a zoneinfo directory: {target}")
zone_key = target.split(marker, 1)[1]
zone = ZoneInfo(zone_key)

if not os.path.exists(out):
    fail("output.csv not found")
with open(src, newline="") as f:
    inp = list(csv.DictReader(f))
with open(out, newline="") as f:
    rows = list(csv.reader(f))
if not rows or rows[0] != ["id", "local_date"]:
    fail(f"bad header: {rows[0] if rows else None}")
body = rows[1:]
if len(body) != len(inp):
    fail(f"expected {len(inp)} data rows, got {len(body)}")
for r, o in zip(inp, body):
    exp_date = datetime.fromtimestamp(int(r["epoch"]), zone).date().isoformat()
    if o != [r["id"], exp_date]:
        fail(f"row {r['id']}: expected {[r['id'], exp_date]}, got {o}")
print(f"PASS: all {len(inp)} rows match local dates in zone {zone_key}")
sys.exit(0)
