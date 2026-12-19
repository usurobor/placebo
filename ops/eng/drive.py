"""Effects: the driver of the eng operation. Read the branch, let `next_action` say what is next, do it, commit what it handed back on the branch and push the branch; until the request lands on main or the work is given up."""
import dataclasses
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from typing import assert_never

from ops.core import attempts
from ops.core.attempts import halt_line
from ops.core.commit.pure import parse, render
from ops.core.commit.shapes import Commit
from ops.core.loop import ROOT, now_et
from ops.core.model import Model
from ops.core.operate import Args, operate, read_tree
from ops.core.shapes import changed
from ops.core.step import Chk, Ctx, Out, Step, StepRecord
from ops.core.testrun import runner_in
from ops.core.tree import Files, Outcome, Tree
from ops.eng.code.step import STEP as CODE, CodeChecked, CodeCtx, CodeOutput
from ops.eng.design.step import STEP as DESIGN, DesignCtx
from ops.eng.git import git, run
from ops.eng.pure import failures, next_action, request_text, unmet, untested
from ops.eng.shapes import BranchState, Design, DesignRecord, DoCode, DoDesign, DoRedesign, DoTest, GiveUp, Land, Spent
from ops.eng.test.step import STEP as TEST, TestCtx


def tree_at(root: pathlib.Path, rev: str) -> Tree:
    with tempfile.TemporaryDirectory() as tmp:
        git(root, "worktree", "add", "-q", "--detach", tmp + "/tree", rev)
        try:
            return read_tree(pathlib.Path(tmp) / "tree")
        finally:
            git(root, "worktree", "remove", "--force", tmp + "/tree")


def log_of(root: pathlib.Path) -> list[tuple[str, Commit | None]]:
    """The branch's commits since main, newest first, each message read as a commit (None: it does not parse)."""
    records = (r.strip().partition("\x00") for r in git(root, "log", "origin/main..HEAD", "--format=%H%x00%B%x01").split("\x01"))
    return [(sha, c if isinstance(c := parse(msg.strip(), None), Commit) else None) for sha, _, msg in records if sha]


def is_halt(c: Commit | None) -> bool:
    return c is not None and (c.type, c.scope) == ("chore", "eng") and c.subject.startswith("halted")


def rounds_used(rec: StepRecord) -> int:
    return len(rec.attempts) or attempts.ATTEMPTS      # a step that never got a reply is as spent as one that used every round


def added(root: pathlib.Path, base: str, folder: str, pattern: str) -> list[str]:
    return [p for p in git(root, "diff", "--name-only", "--diff-filter=A", base, "HEAD", "--", folder).split() if re.fullmatch(pattern, p)]


def state_of(root: pathlib.Path, name: str, spent: Spent) -> tuple[BranchState, str]:
    """The branch as a value, and the output of its tests. Everything but `spent.design` and `spent.test` is read from the branch: the request commits, the halt commit, the design records and the records of the code step."""
    git(root, "fetch", "-q", "origin", "main")
    log = log_of(root)
    ask = next(((sha, c) for sha, c in log if c and c.type == "request"), None)
    marks = [c.type == "request" for _, c in log if c and (c.type == "request" or is_halt(c))]
    folder = f"ops/eng/runs/{name}"
    designs = sorted((root / folder).glob("design*.json"), key=lambda p: (len(p.name), p.name))      # design.json, design-2.json, ...
    design = DesignRecord.model_validate_json(designs[-1].read_text()).design if designs else None
    newest_design = git(root, "log", "-1", "--format=%H", "origin/main..HEAD", "--", f":(glob){folder}/design*.json").strip()
    boundary = next((sha for sha, _ in log if sha in (newest_design, ask[0] if ask else "")), "origin/main")      # the code rounds count from the last request or design
    records = sorted(added(root, boundary, folder, r".*/code-[^/]+/record\.jsonl"))
    seen = [StepRecord.model_validate_json((root / p).read_text()) for p in records]
    now = read_tree(root)
    missing = untested(design, now.text("tools/test_tools.py") or "") if design else ()
    waiting = ask is not None and (design is None or (bool(missing) and not design.unchanged))      # the next step is the design or the tests: running these tests would decide nothing
    tests = Outcome(code=0, text="") if waiting else runner_in(root)(())
    return (BranchState(request=f"{ask[1].subject}\n\n{ask[1].body}".strip() if ask and ask[1] else None, design=design, untested=missing, red=tests.code != 0,
                        unmet=unmet(design, tree_at(root, "origin/main"), now) if design else None, halted=bool(marks) and not marks[0],
                        ahead=int(git(root, "rev-list", "--count", "origin/main..HEAD")) > 0, designs=len(designs),
                        redesigns=len(added(root, ask[0] if ask else "origin/main", folder, r".*/design-\d+\.json")), rejected=seen[-1].error or "" if seen else "",
                        spent=changed(spent, code=sum(rounds_used(r) for r in seen))), tests.text)


def commit(root: pathlib.Path, message: str) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-q", "--allow-empty", "-F", "-", stdin=message)
    git(root, "push", "-q", "origin", "HEAD")


def attempt(root: pathlib.Path, name: str, step: Step[Out, Ctx, Chk, Files], ctx: Ctx, extra: str, model: Model | None) -> StepRecord:
    """Run a step once. Commit and push what it handed back, or its record alone; the record is in `ops/eng/runs/<request>/`."""
    runs = root / "ops" / "eng" / "runs" / name / f"{step.name}-{step.settings.model}-{now_et():%H%M%S%f}"
    with tempfile.TemporaryDirectory() as tmp:
        asked, message = pathlib.Path(tmp, "extra"), pathlib.Path(tmp, "message")
        asked.write_text(extra)
        rc = operate(step, ctx, Args(extra=str(asked), runs=str(runs), message=str(message), fix=False), model, root)
        rec = StepRecord.model_validate_json((runs / "record.jsonl").read_text())
        commit(root, message.read_text() if rc == 0 else render(Commit(type="chore", scope="eng", subject=f"the {step.name} step failed, record only",
                                                                       body=f"What went wrong, in the step's words: {(rec.error or '')[:600]}")))
    return rec


def designed(root: pathlib.Path, name: str, intent: str, model: Model | None, n: int = 1, design: Design | None = None, problem: str = "") -> StepRecord:
    """The design (n=1), or the design asked again with the failure (n=2...), on the strongest model the login can use below Fable (`opus`); when the call fails because that model is unavailable, on `sonnet`.
    `DesignRecord.model` says which."""
    extra = request_text(intent, design, problem, read_tree(root))
    rec = attempt(root, name, DESIGN, DesignCtx(name, n), extra, model)
    if rec.error and rec.error.startswith("model call failed") and re.search("model", rec.error[17:], re.I):
        rec = attempt(root, name, dataclasses.replace(DESIGN, settings=dataclasses.replace(DESIGN.settings, model="sonnet")), DesignCtx(name, n), extra, model)
    return rec


def code_step() -> Step[CodeOutput, CodeCtx, CodeChecked, Files]:
    return dataclasses.replace(CODE, settings=dataclasses.replace(CODE.settings, rounds=attempts.ATTEMPTS))


def give_up(root: pathlib.Path, branch: str, step: str, tried: int, reason: str) -> int:
    """Halt: the branch holds everything, and a commit on it says what failed, how many attempts were made and the branch. Nothing is tried again until a request commit is added."""
    why = " ".join(reason.split())[:200]
    line = f"{branch}: {why}" if step == "eng" else halt_line(f"the {step} step ({why})", tried, branch)
    if step != "eng":
        commit(root, render(Commit(type="chore", scope="eng", subject=f"halted: the {step} step failed after {tried} attempts", body=line)))
    print(line)
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::error::{line}", file=sys.stderr)

    return 1


def land(root: pathlib.Path, branch: str) -> int:
    """Rebase on main, push to main through tools/push.py (the pre-push hook judges it), delete the request branch."""
    git(root, "fetch", "-q", "origin", "main")
    if run(root, "rebase", "origin/main").returncode:
        run(root, "rebase", "--abort")
        return give_up(root, branch, "land", 1, "the rebase on main conflicts")
    git(root, "checkout", "-q", "-B", "main")
    pushed = subprocess.run([sys.executable, "tools/push.py"], cwd=root, capture_output=True, text=True)
    if pushed.returncode:
        git(root, "checkout", "-q", branch)
        return give_up(root, branch, "land", 1, f"main was not updated (tools/push.py exit {pushed.returncode}): {(pushed.stdout + pushed.stderr)[-300:]}")
    run(root, "push", "-q", "origin", "--delete", branch)
    print(f"{branch} landed on main")
    return 0


def drive(root: pathlib.Path = ROOT, model: Model | None = None) -> int:
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()
    name, spent = branch.removeprefix("request/"), Spent()
    while True:
        state, output = state_of(root, name, spent)
        intent = state.request or ""
        match next_action(state):
            case DoDesign():
                step, rec = "design", designed(root, name, intent, model)
                spent = changed(spent, design=spent.design + 1)
            case DoRedesign():
                lost = f"The code step used its {attempts.ATTEMPTS} rounds on the design above and was rejected. The last rejection, with the edits it was given:\n\n{state.rejected}"
                step, rec = "design", designed(root, name, intent, model, state.designs + 1, state.design, lost)
                spent = Spent(design=spent.design + 1)
            case DoTest():
                step, rec = "test", attempt(root, name, TEST, TestCtx(read_tree(root), runner_in(root), state.design), request_text(intent, state.design, ""), model)
                spent = changed(spent, test=spent.test + 1)
            case DoCode():
                step, rec = "code", attempt(root, name, code_step(), CodeCtx(read_tree(root), True, runner_in(root), state.design),
                                            request_text(intent, state.design, failures(output) if state.red else state.unmet or ""), model)
                continue      # the rounds it used are in its record on the branch; the next state counts them
            case Land():
                return land(root, branch)
            case GiveUp(step=why_step, reason=reason):
                return give_up(root, branch, why_step, state.spent.code if why_step == "code" else 1, reason)
            case _ as never:
                assert_never(never)
        if rec.error:
            return give_up(root, branch, step, len(rec.attempts) or 1, rec.error)
