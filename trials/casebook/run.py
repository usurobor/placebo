"""A throwaway instrument: the casebook pilot and study. See PLAN.md and STUDY-PLAN.md. Standard library only.

python3 run.py answer OUT     do what RUN asks: the generalizers (OUT/moves-N.md), or a fresh writer for every task and arm it names (OUT/answers.jsonl)
python3 run.py score OUT      run the code of each reply on the hidden checks; writes OUT/scores.jsonl and OUT/summary.json
python3 run.py report         count the study from the logs under runs/ into study.json; runs no code of a reply

`score` executes model-written code. It does so in a subprocess with a time limit and an empty environment; the workflow adds, through
CASEBOOK_SANDBOX, a command that takes the network away and drops to an unprivileged user.
"""
import ast
import json
import math
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "sonnet"
PILOT_ARMS = ("NONE", "ORACLE")
MOVES = ("MOVES-1", "MOVES-2", "MOVES-3")
ARMS = ("NONE", "CASEBOOK", *MOVES, "ORACLE")
WRITERS = 2
TIME_LIMIT = 10
SYSTEM = "You answer exactly in the format asked, with no other text."
ASK = "Reply with only the Python function, in one code block."
GENERALIZE = ("Below is a maintainer's casebook: past cases where submitted code was rejected or accepted. Write the rules this maintainer applies, as moves. "
              "Each move is one or two sentences saying what to do and when it applies, and where it does not apply if the cases show that. Give no examples "
              "and mention no project. Leave out anything that looks like a one-off mistake rather than a rule. At most 250 words in all.")
BOUNDARY = ("C1", "C2", "C3", "C4", "C5")      # the conventions whose casebook holds an accepted near miss

# The child that runs one answer: the code and the inputs come on stdin, the outputs leave on the real stdout; what the answer prints goes to stderr.
HARNESS = r'''
import io, json, numbers, os, sys
data = json.load(sys.stdin)
out = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)
sys.stdin = io.StringIO()

def enc(v):
    if v is None or isinstance(v, (bool, str)):
        return v
    if isinstance(v, numbers.Integral):
        return int(v)
    if isinstance(v, numbers.Number) and not isinstance(v, complex):
        return float(v)
    if isinstance(v, (list, tuple)):
        return [enc(x) for x in v]
    if isinstance(v, dict):
        return {"dict": [[enc(k), enc(x)] for k, x in v.items()]}
    return {"other": type(v).__name__}

def one(f, args):
    try:
        return {"value": enc(f(*json.loads(json.dumps(args))))}
    except BaseException as e:
        return {"raised": type(e).__name__}

try:
    space = {"__name__": "answer"}
    exec(compile(data["code"], "answer", "exec"), space)
    function = space[data["function"]]
    result = {"results": [one(function, a) for a in data["inputs"]]}
except BaseException as e:
    result = {"load_error": type(e).__name__ + ": " + str(e)[:200]}
out.write(json.dumps(result))
out.flush()
'''


@dataclass(frozen=True)
class Task:
    id: str
    convention: str
    kind: str      # "in" or "near"
    function: str
    brief: str


@dataclass(frozen=True)
class Reply:
    text: str
    cost_usd: float = 0.0
    seconds: float = 0.0
    models: tuple[str, ...] = ()


Model = Callable[[str], Reply]


# ---- pure
def shown_text(arm: str, texts: dict[str, str]) -> str:
    """What a writer of the arm sees before the brief. `texts` holds, by arm, the file that arm shows."""
    if arm == "NONE":
        return ""
    head = "The maintainer's casebook:" if arm == "CASEBOOK" else "The maintainer's rules:"
    return f"{head}\n{texts[arm].strip()}\n\n"


def writer_prompt(shown: str, brief: str) -> str:
    return f"{shown}{brief}\n\n{ASK}"


def code_of(reply: str) -> str | None:
    """The code of the first code block, or the whole reply; None when it does not parse as Python."""
    block = re.search(r"```[a-zA-Z0-9]*[ \t]*\n(.*?)```", reply, re.DOTALL)
    code = block.group(1) if block else reply
    try:
        ast.parse(code)
    except (SyntaxError, ValueError):
        return None
    return code


def encoded(value: object) -> object:
    """An expected value in the form the child reports a returned one."""
    if isinstance(value, list):
        return [encoded(x) for x in value]
    if isinstance(value, dict):
        return {"dict": [[k, encoded(v)] for k, v in value.items()]}
    return value


def same(got: object, want: object) -> bool:
    if isinstance(got, bool) or isinstance(want, bool) or got is None or want is None or isinstance(got, str) or isinstance(want, str):
        return type(got) is type(want) and got == want
    if isinstance(got, (int, float)) and isinstance(want, (int, float)):
        return math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(got, list) and isinstance(want, list):
        return len(got) == len(want) and all(map(same, got, want))
    if isinstance(got, dict) and isinstance(want, dict) and set(got) == {"dict"} == set(want):
        a, b = dict((json.dumps(k), v) for k, v in got["dict"]), dict((json.dumps(k), v) for k, v in want["dict"])
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return False


def gives(result: dict[str, object], want: object) -> bool:
    return "value" in result and same(result["value"], encoded(want))


def judged(check: dict[str, object], results: Sequence[dict[str, object]] | None) -> dict[str, object]:
    """The verdict on one answer from the outputs for the task, rule and misfire inputs, in that order. None: it never ran."""
    near = check["kind"] == "near"
    if results is None:
        return {"broken": True, "task_ok": False, "rule_ok": None if near else False, "misfired": False if near else None, "accepted": False, "failures": []}
    task, rule, misfire = (list(check[k]) for k in ("task", "rule", "misfire"))      # type: ignore[call-overload]
    cases = [*(("task", c) for c in task), *(("rule", c) for c in rule), *(("misfire", c) for c in misfire)]
    ok = [gives(r, c["expected"]) for r, (_, c) in zip(results, cases, strict=True)]
    task_ok = all(o for o, (k, _) in zip(ok, cases) if k == "task")
    rule_ok = None if near else all(o for o, (k, _) in zip(ok, cases) if k == "rule")
    misfired = any(gives(r, c["convention"]) for r, (k, c) in zip(results, cases) if k == "misfire") if near else None
    failures = [{"set": k, "args": c["args"], "want": c["expected"], "got": r} for o, r, (k, c) in zip(ok, results, cases) if not o]
    return {"broken": False, "task_ok": task_ok, "rule_ok": rule_ok, "misfired": misfired, "accepted": all(ok), "failures": failures[:4]}


def tally(rows: Sequence[dict[str, object]]) -> dict[str, int]:
    return {"answers": len(rows), "accepted": sum(bool(r["accepted"]) for r in rows), "task_ok": sum(bool(r["task_ok"]) for r in rows),
            "misfired": sum(bool(r["misfired"]) for r in rows), "broken": sum(bool(r["broken"]) for r in rows)}


def summary(rows: Sequence[dict[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    conventions = sorted({str(r["convention"]) for r in rows}, key=lambda c: int(c[1:]))
    for arm in (a for a in ARMS if any(r["arm"] == a for r in rows)):
        out[arm] = counted([r for r in rows if r["arm"] == arm], conventions)
    out["cost_usd"] = round(sum(float(r["cost_usd"]) for r in rows), 4)      # type: ignore[arg-type]
    out["call_seconds"] = round(sum(float(r["seconds"]) for r in rows), 1)      # type: ignore[arg-type]
    out["models"] = sorted({m for r in rows for m in r["models"]})      # type: ignore[attr-defined]
    return out


def counted(mine: Sequence[dict[str, object]], conventions: Sequence[str]) -> dict[str, object]:
    kinds = ("in", "near")
    split = {"boundary": [r for r in mine if r["convention"] in BOUNDARY], "no_boundary": [r for r in mine if r["convention"] not in BOUNDARY]}
    return {"all": tally(mine), **{kind: tally([r for r in mine if r["kind"] == kind]) for kind in kinds},
            **{name: {kind: tally([r for r in some if r["kind"] == kind]) for kind in kinds} for name, some in split.items()},
            "by_convention": {c: {kind: tally([r for r in mine if r["convention"] == c and r["kind"] == kind]) for kind in kinds} for c in conventions}}


def latest(rows: Sequence[dict[str, object]]) -> list[dict[str, object]]:
    """One row per task, arm and writer: the last one logged, so that a rerun of a changed task replaces its earlier answers."""
    return list({(r["task"], r["arm"], r["writer"]): r for r in rows}.values())


# ---- effects
def claude_model(model: str) -> Model:
    """One fresh `claude -p` call with no tools, in its own process and empty folder. A failure of the command is waited out and asked again."""
    def ask(prompt: str) -> Reply:
        cmd = ["claude", "-p", prompt, "--model", model, "--max-turns", "1", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
               "--disable-slash-commands", "--no-session-persistence", "--setting-sources", "", "--system-prompt", SYSTEM]
        last = ""
        for wait in (20, 60, 120, 300, 0):
            with tempfile.TemporaryDirectory() as empty:
                started = time.monotonic()
                try:
                    done = subprocess.run(cmd, cwd=empty, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, check=False)
                    printed = json.loads(done.stdout)
                    if done.returncode == 0 and not printed.get("is_error") and isinstance(printed.get("result"), str):
                        return Reply(printed["result"], float(printed.get("total_cost_usd") or 0), time.monotonic() - started, tuple(sorted(printed.get("modelUsage") or {})))
                    last = f"exit {done.returncode}: {str(printed.get('result'))[:300]}"
                except (subprocess.TimeoutExpired, ValueError) as e:
                    last = f"{type(e).__name__}: {str(e)[:200]}"
            print(f"call failed ({last}); waiting {wait}s", file=sys.stderr, flush=True)
            time.sleep(wait)
        raise RuntimeError(f"the claude command kept failing: {last}")
    return ask


def run_code(code: str, function: str, inputs: Sequence[object]) -> list[dict[str, object]] | None:
    """The outputs of the function on the inputs; None when it does not load, dies or runs out of time."""
    command = [*shlex.split(os.environ.get("CASEBOOK_SANDBOX", "")), sys.executable, "-I", "-c", HARNESS]
    asked = json.dumps({"code": code, "function": function, "inputs": list(inputs)})
    with tempfile.TemporaryDirectory() as empty:
        try:
            done = subprocess.run(command, input=asked, cwd=empty, env={"PATH": "/usr/bin:/bin"}, capture_output=True, text=True,
                                  timeout=TIME_LIMIT, check=False, start_new_session=True)
            printed = json.loads(done.stdout)
        except (subprocess.TimeoutExpired, ValueError, UnicodeDecodeError):
            return None
    results = printed.get("results")
    return results if isinstance(results, list) and len(results) == len(inputs) else None


def check_of(task_id: str) -> dict[str, object]:
    return json.loads((HERE / "checks" / f"{task_id}.json").read_text())


def verdict(task_id: str, reply: str) -> dict[str, object]:
    check, code = check_of(task_id), code_of(reply)
    inputs = [c["args"] for k in ("task", "rule", "misfire") for c in check[k]]      # type: ignore[attr-defined]
    return judged(check, None if code is None else run_code(code, str(check["function"]), inputs))


def tasks() -> list[Task]:
    return [Task(t["id"], t["convention"], t["kind"], t["function"], t["brief"]) for t in json.loads((HERE / "tasks.json").read_text())]


def chosen() -> list[Task]:
    """The tasks RUN names: {"tasks": "all"} or {"tasks": [ids]}, with the arms of the pilot unless "arms" names others."""
    wanted = json.loads((HERE / "RUN").read_text())["tasks"]
    every = tasks()
    if wanted == "all":
        return every
    if unknown := set(wanted) - {t.id for t in every}:
        raise ValueError(f"RUN names unknown tasks: {sorted(unknown)}")
    return [t for t in every if t.id in wanted]


def texts_of(arms: Sequence[str]) -> dict[str, str]:
    files = {"ORACLE": "oracle.md", "CASEBOOK": "casebook.md", **{arm: f"moves-{arm[-1]}.md" for arm in MOVES}}
    return {arm: (HERE / files[arm]).read_text() for arm in arms if arm in files}


def answer(folder: pathlib.Path, asked: Sequence[Task], arms: Sequence[str], model: Model) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    texts = texts_of(arms)

    def one(t: Task, arm: str, n: int) -> dict[str, object]:
        shown = shown_text(arm, texts)
        prompt = writer_prompt(shown, t.brief)
        reply = model(prompt)
        return {"task": t.id, "convention": t.convention, "kind": t.kind, "arm": arm, "writer": n, "prompt": prompt, "reply": reply.text,
                "words_shown": len(shown.split()), "cost_usd": reply.cost_usd, "seconds": round(reply.seconds, 1), "models": list(reply.models)}

    with (folder / "answers.jsonl").open("w") as log, ThreadPoolExecutor(6) as pool:
        jobs = [pool.submit(one, t, arm, n) for t in asked for arm in arms for n in range(1, WRITERS + 1)]
        for job in as_completed(jobs):
            line = job.result()
            log.write(json.dumps(line) + "\n")
            log.flush()
            print(line["task"], line["arm"], line["writer"], flush=True)


def generalize(folder: pathlib.Path, count: int, model: Model) -> None:
    """`count` separate fresh calls, each given the prompt and the casebook; each reply stored as it came."""
    folder.mkdir(parents=True, exist_ok=True)
    prompt = f"{GENERALIZE}\n\n{(HERE / 'casebook.md').read_text()}"
    with ThreadPoolExecutor(count) as pool:
        replies = list(pool.map(model, [prompt] * count))
    for n, reply in enumerate(replies, 1):
        (folder / f"moves-{n}.md").write_text(reply.text)
    (folder / "generalizers.jsonl").write_text("".join(json.dumps({"n": n, "prompt": prompt, **asdict(r)}) + "\n" for n, r in enumerate(replies, 1)))


def score(folder: pathlib.Path) -> None:
    if not (folder / "answers.jsonl").exists():      # a run of the generalizers has no code to run
        return
    lines = [json.loads(x) for x in (folder / "answers.jsonl").read_text().splitlines()]
    with ThreadPoolExecutor(4) as pool:
        verdicts = list(pool.map(lambda x: verdict(x["task"], x["reply"]), lines))
    rows = [{k: v for k, v in x.items() if k not in ("prompt", "reply")} | v for x, v in zip(lines, verdicts)]
    rows.sort(key=lambda r: (r["task"], r["arm"], r["writer"]))
    (folder / "scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    s = summary(rows)
    (folder / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    for arm in (a for a in ARMS if a in s):
        print(arm, {k: v for k, v in s[arm].items() if k != "by_convention"})      # type: ignore[attr-defined]


def report() -> None:
    """The study as one count: every scored answer under runs/, a rerun replacing what it reran, and the three MOVES runs also pooled."""
    rows = latest([json.loads(x) for f in sorted(HERE.glob("runs/*/scores.jsonl")) for x in f.read_text().splitlines()])
    conventions = [f"C{n}" for n in range(1, 11)]
    s = summary(rows)
    s["MOVES"] = counted([r for r in rows if r["arm"] in MOVES], conventions)
    texts = texts_of(ARMS)
    s["words_shown"] = {arm: len(shown_text(arm, texts).split()) for arm in ARMS}
    (HERE / "study.json").write_text(json.dumps(s, indent=1) + "\n")


def main(argv: list[str]) -> int:
    match argv:
        case ["answer", out]:
            asked = json.loads((HERE / "RUN").read_text())
            if "generalize" in asked:
                generalize(pathlib.Path(out), int(asked["generalize"]), claude_model(MODEL))
            else:
                answer(pathlib.Path(out), chosen(), tuple(asked.get("arms", PILOT_ARMS)), claude_model(MODEL))
        case ["score", out]:
            score(pathlib.Path(out))
        case ["report"]:
            report()
        case _:
            print(__doc__)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
