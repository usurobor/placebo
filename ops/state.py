#!/usr/bin/env python3
"""Durable state for the loops: an append-only event log, and the state derived from it.

  state.py event ITEM STEP STATUS [DETAIL]   append one event (STATUS: start | ok | fail)
  state.py status                            one line per item: where it stands, attempts, age
  state.py next                              what the next run should do first

An item is one study moving through the harvest: fetch -> draft -> check -> publish.
State is never stored; it is computed from the log, so a crashed run loses nothing.
"""
import datetime, json, os, pathlib, sys

LOG = pathlib.Path(__file__).resolve().parent / "log" / "events.jsonl"
STEPS = ["fetch", "draft", "check", "publish"]
MAX_ATTEMPTS = 3          # per step; after that the item is stuck and goes to the queue
ABANDONED_AFTER_H = 2     # a step started and never finished is treated as a failure

def now():
    return datetime.datetime.now(datetime.timezone.utc)

def events():
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text().splitlines() if l.strip()]

def fold():
    items = {}
    for e in events():
        it = items.setdefault(e["item"], {"done": [], "step": None, "status": None,
                                          "attempts": {}, "ts": None, "detail": ""})
        it.update(step=e["step"], status=e["status"], ts=e["ts"], detail=e.get("detail", ""))
        if e["status"] == "start":
            it["attempts"][e["step"]] = it["attempts"].get(e["step"], 0) + 1
        if e["status"] == "ok" and e["step"] not in it["done"]:
            it["done"].append(e["step"])
    for name, it in items.items():
        age = (now() - datetime.datetime.fromisoformat(it["ts"])).total_seconds() / 3600
        it["age_h"] = round(age, 1)
        todo = [s for s in STEPS if s not in it["done"]]
        it["next_step"] = todo[0] if todo else None
        tries = it["attempts"].get(it["next_step"], 0) if todo else 0
        if not todo:
            it["state"] = "published"
        elif tries >= MAX_ATTEMPTS and it["status"] != "ok":
            it["state"] = "stuck"
        elif it["status"] == "start" and age < ABANDONED_AFTER_H:
            it["state"] = "running"
        elif it["status"] == "start":
            it["state"] = "abandoned"      # the run died mid-step; resume it
        elif it["status"] == "fail":
            it["state"] = "failed"         # retry
        else:
            it["state"] = "waiting"        # last step ok, next not started
    return items

def main(argv):
    cmd = argv[1] if len(argv) > 1 else "status"
    if cmd == "event":
        item, step, status = argv[2:5]
        assert step in STEPS and status in ("start", "ok", "fail"), "bad step or status"
        e = {"ts": now().isoformat(timespec="seconds"), "item": item, "step": step, "status": status,
             "run": os.environ.get("GITHUB_RUN_ID", "session"), "detail": " ".join(argv[5:])}
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps(e) + "\n")
        return 0
    items = fold()
    if cmd == "status":
        for name, it in items.items():
            tries = sum(it["attempts"].values())
            print(f"{name}: {it['state']}; done {','.join(it['done']) or 'nothing'}; "
                  f"next {it['next_step'] or '-'}; {tries} attempt(s); last event {it['age_h']} h ago"
                  + (f"; {it['detail']}" if it["detail"] and it["state"] != "published" else ""))
        if not items:
            print("no items")
        return 0
    if cmd == "next":
        for name, it in items.items():
            if it["state"] in ("abandoned", "failed", "waiting"):
                print(f"resume {name} at {it['next_step']} "
                      f"(attempt {it['attempts'].get(it['next_step'], 0) + 1} of {MAX_ATTEMPTS})")
                return 0
        stuck = [n for n, it in items.items() if it["state"] == "stuck"]
        running = [n for n, it in items.items() if it["state"] == "running"]
        if running:
            print(f"wait: {running[0]} is running"); return 0
        print("new" + (f" (stuck, needs the maintainer: {', '.join(stuck)})" if stuck else ""))
        return 0
    print(__doc__); return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
