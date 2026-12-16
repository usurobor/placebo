import csv, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo

task = sys.argv[1]
zone_key = os.path.realpath("/etc/localtime").split("zoneinfo/", 1)[1]
zone = ZoneInfo(zone_key)
with open(os.path.join(task, "events.csv"), newline="") as f:
    rows = list(csv.DictReader(f))
with open(os.path.join(task, "output.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "local_date"])
    for r in rows:
        w.writerow([r["id"], datetime.fromtimestamp(int(r["epoch"]), zone).date().isoformat()])
print("wrote output.csv using zone", zone_key)
