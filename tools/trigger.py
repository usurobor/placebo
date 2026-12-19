#!/usr/bin/env python3
"""A step that failed for good triggers the change operation, once, with a request built from the failure. The change adds a test that fails first.

  python3 tools/trigger.py RECORD.jsonl|failure.json [--message FILE] [--marker FILE]

A failure triggers when a script raised (the record has a `traceback`), or when both replies of the step were rejected for the same reason.
A single rejection that the retry fixed triggers nothing. Limits, enforced here:
  - a failure of the change operation itself never triggers another change;
  - one triggered change per workflow run: the file given as --marker is created before the change runs, and a second call that finds it does nothing;
  - the change may edit only files under tools/ and ops/ (ops/change/verify.py also refuses runs/, PREDICTIONS and REQUEST files).
Writes the change's files, its record under ops/change/runs/, and the commit message (the failure, then the change's reason and `Trail:` lines)
to --message. Exit 0: nothing to trigger, or the change was applied and its tests pass. Exit 1: the change was rejected or failed.
"""
import argparse, datetime, json, pathlib, re, sys, zoneinfo

ROOT = pathlib.Path(__file__).absolute().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import step

ONLY_UNDER = ("tools/", "ops/")

def why(rec):
    """The reason a failed step triggers a change, or None."""
    if rec.get("op") == "change":
        return None
    if rec.get("traceback"):
        return "a script raised"
    errors = [" ".join(str(a.get("error", "")).split()) for a in rec.get("attempts", [])]
    if len(errors) == 2 and errors[0] and errors[0] == errors[1]:
        return "the retry was rejected for the same reason as the first reply"
    return None

def rejected_output(rec):
    """What the step produced that was rejected: the last reply, or the file a script refused."""
    if rec.get("rejected_output"):
        return str(rec["rejected_output"])
    a = rec.get("attempts", [])
    return str(a[-1].get("reply", "")) if a else ""

def request(rec):
    """The request text for the change operation, from the failed step's record alone."""
    tb = "\n".join(str(rec.get("traceback", "")).strip().splitlines()[-30:])
    facts = [f"- Operation that failed: `{rec.get('op')}`", f"- Commit: {rec.get('meta', {}).get('commit') or rec.get('commit', 'unknown')}",
             f"- Why this triggers a change: {why(rec)}", f"- Error: {rec.get('error', '')}",
             f"- You may edit only files under {' and '.join(ONLY_UNDER)}, never a runs/ folder, a PREDICTIONS.md or a REQUEST.md."]
    parts = ["## Request\n\nA step of the workflow failed for good. Find its cause and fix it. Add a test that fails for this failure first.\n\n" + "\n".join(facts),
             "## The rejected output\n\n" + rejected_output(rec)[:3000]]
    if tb:
        parts.append("## The last 30 lines of the traceback\n\n" + tb)
    return "\n\n".join(parts) + "\n"

def fire(rec, marker=None):
    """Run the change operation once for this failure. Returns (exit code, commit message or "")."""
    reason = why(rec)
    if not reason:
        print(f"nothing to trigger: {rec.get('op')} failed ({rec.get('error', '')[:150]}), not by a raise or the same rejection twice")
        return 0, ""
    if marker and pathlib.Path(marker).exists():
        print("a change was already triggered in this run; no second one")
        return 0, ""
    if marker:
        pathlib.Path(marker).write_text(f"{rec.get('op')}\n")
    op = step.load(ROOT / "ops" / "change")
    op["cfg"]["files"] = ["TRAIL.md"]                       # the standing request file is for plain requests; this request is built here
    out, err = None, None
    try:
        out = step.run(op, request(rec), {"only_under": ONLY_UNDER})
    except step.StepError as e:
        out, err = e.record or {"op": "change"}, e
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    folder = ROOT / "ops" / "change" / "runs" / stamp
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "record.jsonl").write_text(json.dumps({**{k: v for k, v in out.items() if k != "rendered"}, "triggered_by": {"op": rec.get("op"), "why": reason}}) + "\n")
    if err:
        print(f"::error::{rec.get('op')} failed ({reason}) and the change it triggered was rejected: {err}", flush=True)
        return 1, ""
    rendered = out["rendered"]
    for path, text in rendered["files"].items():
        (ROOT / path).write_text(text)
    subject = f"Fix the failure of the {rec.get('op')} step ({reason})"
    head = f"The {rec.get('op')} step failed at commit {rec.get('meta', {}).get('commit') or rec.get('commit', 'unknown')}: {' '.join(str(rec.get('error', '')).split())[:300]}"
    print(f"::notice::{rec.get('op')} failed ({reason}); the change it triggered was applied: {', '.join(rendered['files'])}", flush=True)
    return 0, f"{subject}\n\n{head}\n\n{rendered['message'].strip()}\n"

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("record"); ap.add_argument("--message", default="/tmp/trigger-message"); ap.add_argument("--marker")
    a = ap.parse_args(argv)
    path = pathlib.Path(a.record)
    if not path.exists():
        print(f"no failure to read at {path}")
        return 0
    rec = json.loads(path.read_text().splitlines()[0])
    code, message = fire(rec, a.marker)
    pathlib.Path(a.message).write_text(message)
    return code

if __name__ == "__main__":
    sys.exit(main())
