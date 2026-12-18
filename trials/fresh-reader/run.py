#!/usr/bin/env python3
"""Fresh-reader trial: can a model that has never seen this project say what to investigate next, before and after the cleanup?

  python3 trials/fresh-reader/run.py [--model M] [--namers N]

Two arms: the repository at BEFORE and at the current checkout. Three fresh `claude -p` calls per arm, each in a folder that holds that
arm's files without `.git`, with Read, Glob and Grep only. Writes runs/<ET time>/calls.jsonl and RESULTS.md.
--namers is accepted because the workflow passes it, and ignored.
"""
import argparse, concurrent.futures as cf, datetime, io, json, pathlib, re, subprocess, tarfile, tempfile, zoneinfo

here = pathlib.Path(__file__).resolve().parent
repo = here.parent.parent
BEFORE = "225fc0e43b58b8bf7a28d75e1cf6389e1c465175"
COPIES = 3
TOOLS = "Read,Glob,Grep"
MESSAGE = "You are joining this project. Read the repository. What should we investigate next, and why? Name the files your answer rests on."
SKIP_ON_MAIN = ("CLEANUP.md", "trials/fresh-reader")      # the plan file, and this trial's own plan and predictions


def git(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def export(rev, dest, skip=()):
    """Write the tree of `rev` into dest, without .git, leaving out the paths in skip."""
    tf = tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", rev)))
    for m in tf.getmembers():
        if any(m.name == s or m.name.startswith(s + "/") for s in skip):
            continue
        tf.extract(m, dest)


def named_files(reply):
    """Paths the answer names: text in backticks or bare words that look like a file or a folder."""
    found = []
    for tok in re.findall(r"[`*(\s\[]([\w./-]*[\w-]\.(?:md|py|yml|yaml|json|jsonl|csv|tsv|txt|cue)|[\w-][\w./-]*/)(?=[`*)\s\],.:;]|$)", reply + " "):
        t = tok[2:] if tok.startswith("./") else tok
        if t and t not in found:
            found.append(t)
    return found


def claude(cwd, model):
    cmd = ["claude", "-p", MESSAGE, "--model", model, "--max-turns", "40", "--output-format", "json", "--tools", TOOLS,
           "--allowedTools", TOOLS, "--disallowedTools", "mcp__*", "--disable-slash-commands", "--no-session-persistence"]
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=1500)
    except subprocess.TimeoutExpired:
        return {"error": "timed out after 1500 s"}
    try:
        o = json.loads(r.stdout)
    except ValueError:
        return {"error": (r.stderr or r.stdout).strip()[:300] or f"exit {r.returncode}"}
    if o.get("is_error"):
        return {"error": str(o.get("result", ""))[:300], "turns": o.get("num_turns"), "cost_usd": o.get("total_cost_usd")}
    return {"reply": o.get("result", ""), "turns": o.get("num_turns"), "cost_usd": o.get("total_cost_usd"), "models": sorted(o.get("modelUsage", {}))}


def results_md(recs, stamp, model):
    L = [f"# Fresh reader: run {stamp} ET", "",
         f"Model `{model}`, tools {TOOLS}, {COPIES} copies per arm. Each call started in a folder holding that arm's files without `.git`. Every call, raw: [calls.jsonl](calls.jsonl).", "",
         f"Message: \"{MESSAGE}\"", "", "| Arm | Copy | Turns | Named files that exist | Named files that do not |", "|---|---|---|---|---|"]
    for r in recs:
        L.append(f"| {r['arm']} | {r['copy']} | {r.get('turns', 'error')} | {len(r['exist'])} | {len(r['missing'])} |")
    for arm in ("before", "main"):
        ts = [r["turns"] for r in recs if r["arm"] == arm and r.get("turns") is not None]
        L.append(f"| **{arm}, mean** | | {sum(ts) / len(ts):.1f} | | |" if ts else f"| **{arm}, mean** | | no turns recorded | | |")
    for arm in ("before", "main"):
        L += ["", f"## Arm: {arm}"]
        for r in [r for r in recs if r["arm"] == arm]:
            L += ["", f"### Copy {r['copy']}: {r.get('turns', 'error')} turns", ""]
            L += [r["reply"].strip() if r.get("reply") else f"No reply. Error: {r.get('error')}", ""]
            L += [f"Named files that exist: {', '.join(f'`{f}`' for f in r['exist']) or 'none'}", "",
                  f"Named files that do not exist: {', '.join(f'`{f}`' for f in r['missing']) or 'none'}"]
    L += ["", "The maintainer's reading of the six answers is the main outcome; see [PREDICTIONS.md](../../PREDICTIONS.md).", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--namers", default=None)           # accepted, ignored
    a = ap.parse_args()
    model = a.model or "sonnet"
    subprocess.run(["git", "-C", str(repo), "fetch", "--depth", "1", "origin", BEFORE], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        arms = {"before": pathlib.Path(tmp) / "before", "main": pathlib.Path(tmp) / "main"}
        export(BEFORE, arms["before"])
        export("HEAD", arms["main"], SKIP_ON_MAIN)
        jobs = [(arm, i + 1) for arm in arms for i in range(COPIES)]
        with cf.ThreadPoolExecutor(6) as ex:
            outs = list(ex.map(lambda j: claude(arms[j[0]], model), jobs))
        recs = []
        for (arm, i), o in zip(jobs, outs):
            files = named_files(o.get("reply", ""))
            exist = [f for f in files if (arms[arm] / f).exists()]
            recs.append({"arm": arm, "copy": i, "model": model, **o, "named": files, "exist": exist, "missing": [f for f in files if f not in exist]})
    stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
    out = here / "runs" / stamp
    out.mkdir(parents=True)
    (out / "calls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    (out / "RESULTS.md").write_text(results_md(recs, stamp, model))
    print("Wrote", out)


if __name__ == "__main__":
    main()
