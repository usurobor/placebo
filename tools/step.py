#!/usr/bin/env python3
"""The one loop: build the input, call the model, validate, verify (one retry with the error if either rejects), render, hand back what to commit.

  python3 tools/step.py ops/<name> [--extra FILE] [--files A,B] [--ctx JSON] [--runs DIR] [--message FILE]
  python3 tools/step.py ops/<name> --rerender RECORD.jsonl      # render again from a stored record, no model

A folder under ops/ holds four files and nothing here knows what they are for:
  instruction.md  YAML front matter (model, tools, max_turns, system, cwd: repo, files), then the text the model is given
  schema.cue      `#Output` is the shape the model must return; `#Example` is one valid value, shown to the model
  verify.py       verify(output, ctx) -> checked (JSON-able); raises ValueError to reject the whole output
  render.py       render(output, checked, meta) -> {"files": {path: text}, "message": commit message, ...}
The model's whole reply must be one JSON value. It is checked with `cue vet`; on failure it is called once more with the
error. The record (input, every raw reply, output, checked, meta) is written as JSON lines beside the rendered files.
`--files` replaces the `files` of instruction.md; `--ctx` is a JSON object handed to verify.py. When a script raised, `failure.md` is written beside the record.
"""
import argparse, datetime, importlib.util, json, pathlib, re, shutil, subprocess, sys, tempfile, traceback, zoneinfo
import yaml

ROOT = pathlib.Path(__file__).absolute().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

class StepError(Exception):
    def __init__(self, msg, record=None):
        super().__init__(msg)
        self.record = record

def load(opdir):
    d = pathlib.Path(opdir)
    m = re.match(r"---\n(.*?)\n---\n(.*)", (d / "instruction.md").read_text(), re.S)
    mods = []
    for n in ("verify", "render"):
        spec = importlib.util.spec_from_file_location(f"{d.name}_{n}", d / f"{n}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mods.append(mod)
    return dict(dir=d, cfg=yaml.safe_load(m.group(1)), body=m.group(2).strip(), schema=(d / "schema.cue").read_text(),
                verify=mods[0].verify, render=mods[1].render)

def build_input(op, extra=""):
    parts = [op["body"], "## Schema and one valid example (CUE)\n\n" + op["schema"].strip(),
             "## Your reply\n\nOne JSON value that satisfies `#Output`, and nothing else: no code fence, no text before or after it."]
    for f in op["cfg"].get("files", []):
        parts.append(f"## {f}\n\n" + (ROOT / f).read_text().strip())
    return "\n\n".join(parts + ([extra.strip()] if extra.strip() else []))

def claude(text, model, tools=(), max_turns=1, system=None, cwd=None, resume=None, persist=False, timeout=600):
    """The one place a model is called: a fresh headless `claude -p`. Returns {"reply", "turns", "cost_usd", "models", "session_id"},
    or {"error": ...} when the call timed out, returned no JSON or reported an error. With no `cwd` it runs in an empty folder,
    so a model with no tools sees no project files. `resume` continues a session, which needs persist=True on the first call."""
    cmd = ["claude", "-p", text, "--model", model, "--max-turns", str(max_turns), "--output-format", "json",
           "--tools", ",".join(tools), "--disallowedTools", "mcp__*", "--disable-slash-commands"]
    if not persist:
        cmd.append("--no-session-persistence")
    if tools:
        cmd += ["--allowedTools", ",".join(tools)]
    if system:
        cmd += ["--system-prompt", system]
    if resume:
        cmd += ["--resume", resume]
    with tempfile.TemporaryDirectory() as empty:
        try:
            r = subprocess.run(cmd, cwd=cwd or empty, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"error": f"timed out after {timeout} s"}
    try:
        out = json.loads(r.stdout)
    except ValueError:
        return {"error": (r.stderr or r.stdout).strip()[:300] or f"exit {r.returncode}"}
    if out.get("is_error"):
        return {"error": str(out.get("result", ""))[:300], "turns": out.get("num_turns"), "cost_usd": out.get("total_cost_usd")}
    return {"reply": out.get("result", ""), "turns": out.get("num_turns"), "cost_usd": out.get("total_cost_usd"),
            "models": sorted(out.get("modelUsage", {})), "session_id": out.get("session_id")}

def call_model(cfg, text):
    tools = cfg.get("tools", [])
    r = claude(text, cfg.get("model", "sonnet"), tools, cfg.get("max_turns", 1), cfg.get("system"),
               cwd=ROOT if cfg.get("cwd") == "repo" else None, timeout=1800)     # `cwd: repo` lets the model work in the repository
    if "error" in r:
        raise StepError("model call failed: " + r["error"])
    return {k: r[k] for k in ("reply", "turns", "cost_usd", "models")}

def validate(op, text):
    try:
        out = json.loads(text)
    except ValueError as e:
        raise ValueError(f"the reply is not one JSON value: {e}")
    if not shutil.which("cue"):
        raise StepError("cue is not installed")
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "out.json").write_text(text)
        r = subprocess.run(["cue", "vet", "-c", "-d", "#Output", str(op["dir"] / "schema.cue"), str(pathlib.Path(d) / "out.json")],
                           capture_output=True, text=True)
    if r.returncode:
        raise ValueError("cue vet rejected the reply:\n" + (r.stderr or r.stdout).strip()[:2000])
    return out

def sha():
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip()

def raised(rec, e):
    """A script (the schema check, verify.py or render.py) raised something other than a rejection: the record keeps the traceback."""
    rec["error"], rec["traceback"] = f"{type(e).__name__}: {e}", traceback.format_exc()
    return StepError(rec["error"], rec)

def run(op, extra="", ctx=None):
    """One pass of the loop. Returns the record plus `rendered`; raises StepError (with .record) when it fails.
    A ValueError from the schema check or verify.py is a rejection and gets one retry. Any other exception is a script failing:
    the step stops and the record holds `traceback`."""
    text = build_input(op, extra)
    rec = {"op": op["dir"].name, "input": text, "attempts": []}
    prompt, out, checked = text, None, None
    for _ in range(2):
        try:
            r = call_model(op["cfg"], prompt)
        except StepError as e:
            rec["error"] = str(e)
            raise StepError(str(e), rec)
        rec["attempts"].append(r)
        try:
            out = validate(op, r["reply"])
            checked = op["verify"](out, {"root": ROOT, **(ctx or {})})
            break
        except ValueError as e:
            r["error"], rec["output"], out = str(e), out, None
            prompt = text + f"\n\n## Your previous reply was rejected\n\n{e}\n\nReturn the corrected JSON value only."
        except StepError as e:
            rec["error"] = str(e)
            raise StepError(str(e), rec)
        except Exception as e:
            raise raised(rec, e)
    if out is None:
        rec["error"] = "rejected after one retry: " + rec["attempts"][-1]["error"]
        raise StepError(rec["error"], rec)
    a = rec["attempts"]
    rec["meta"] = {"commit": sha(), "model": op["cfg"].get("model", "sonnet"), "turns": sum(x["turns"] or 0 for x in a),
                   "cost": round(sum(x["cost_usd"] or 0 for x in a), 4), "attempts": len(a),
                   "when": datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%d %b %Y, %H:%M ET")}
    rec["output"], rec["checked"] = out, checked
    try:
        rec["rendered"] = op["render"](out, rec["checked"], rec["meta"])
    except Exception as e:
        raise raised(rec, e)
    return rec

def failure_text(rec):
    """What a person or an operation needs to reproduce a failure, from the failed step's record alone: the step, the commit, the error,
    the rejected output and the last 30 lines of the traceback."""
    tb = "\n".join(str(rec.get("traceback", "")).strip().splitlines()[-30:])
    return (f"## The failure\n\n- Step: `{rec.get('op')}`\n- Commit: {rec.get('meta', {}).get('commit') or rec.get('commit', 'unknown')}\n- Error: {rec.get('error', '')}\n\n"
            f"## The rejected output\n\n{str(rec.get('rejected_output') or (rec.get('attempts') or [{}])[-1].get('reply', ''))[:3000]}\n\n## The last 30 lines of the traceback\n\n{tb}\n")

def rerender(op, rec):
    return op["render"](rec["output"], rec["checked"], rec["meta"])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("op"); ap.add_argument("--extra"); ap.add_argument("--runs"); ap.add_argument("--message", default="/tmp/step-message")
    ap.add_argument("--rerender"); ap.add_argument("--files"); ap.add_argument("--ctx", default="{}")
    a = ap.parse_args()
    op = load(a.op)
    if a.files:
        op["cfg"]["files"] = a.files.split(",")
    rec = err = None
    if a.rerender:
        rec = json.loads(pathlib.Path(a.rerender).read_text().splitlines()[0])
        rec["rendered"] = rerender(op, rec)
    else:
        try:
            rec = run(op, pathlib.Path(a.extra).read_text() if a.extra else "", json.loads(a.ctx))
        except StepError as e:
            rec, err = e.record or {"op": op["dir"].name, "error": str(e)}, e
        stamp = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%Y-%m-%d-%H%M")
        runs = pathlib.Path(a.runs) if a.runs else op["dir"] / "runs" / stamp
        runs.mkdir(parents=True, exist_ok=True)
        (runs / "record.jsonl").write_text(json.dumps({k: v for k, v in rec.items() if k != "rendered"}) + "\n")
        if rec.get("traceback"):
            (runs / "failure.md").write_text(failure_text(rec))
    if err:
        print(f"step failed: {err}", file=sys.stderr)
        sys.exit(1)
    for path, text in rec["rendered"].get("files", {}).items():
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / path).write_text(text)
    pathlib.Path(a.message).write_text(rec["rendered"].get("message", ""))
    print("wrote", ", ".join(rec["rendered"].get("files", {})) or "nothing")

if __name__ == "__main__":
    main()
