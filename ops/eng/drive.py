"""Effects: the driver of the eng operation. Read the branch, let `next_action` say what is next, do it, commit what it handed back on the branch and push the branch; until the request lands on main or the work is given up."""
import dataclasses
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from typing import assert_never

from ops.core.commit.pure import parse, render
from ops.core.commit.shapes import Commit
from ops.core.loop import ROOT, now_et
from ops.core.model import Model
from ops.core.operate import Args, operate, read_tree
from ops.core.shapes import changed
from ops.core.step import Chk, Ctx, Out, Step, StepRecord
from ops.core.testrun import runner_in
from ops.core.tree import Files, Outcome, Tree
from ops.eng.code.step import STEP as CODE, CodeCtx
from ops.eng.design.step import STEP as DESIGN, DesignCtx
from ops.eng.git import git, run
from ops.eng.pure import CODE_ROUNDS, failures, next_action, request_text, unmet, untested
from ops.eng.shapes import BranchState, DesignRecord, DoCode, DoDesign, DoTest, GiveUp, Land, Spent
from ops.eng.test.step import STEP as TEST, TestCtx


def tree_at(root: pathlib.Path, rev: str) -> Tree:
    with tempfile.TemporaryDirectory() as tmp:
        git(root, "worktree", "add", "-q", "--detach", tmp + "/tree", rev)
        try:
            return read_tree(pathlib.Path(tmp) / "tree")
        finally:
            git(root, "worktree", "remove", "--force", tmp + "/tree")


def state_of(root: pathlib.Path, name: str, spent: Spent) -> tuple[BranchState, str]:
    """The branch as a value, and the output of its tests."""
    git(root, "fetch", "-q", "origin", "main")
    asked = [c for m in git(root, "log", "origin/main..HEAD", "--format=%B%x01").split("\x01") if isinstance(c := parse(m.strip(), None), Commit) and c.type == "request"]
    path = root / "ops" / "eng" / "runs" / name / "design.json"
    design = DesignRecord.model_validate_json(path.read_text()).design if path.exists() else None
    now = read_tree(root)
    missing = untested(design, now.text("tools/test_tools.py") or "") if design else ()
    waiting = bool(asked) and (design is None or (bool(missing) and not design.unchanged))      # the next step is the design or the tests: running these tests would decide nothing
    tests = Outcome(code=0, text="") if waiting else runner_in(root)(())
    return (BranchState(request=f"{asked[0].subject}\n\n{asked[0].body}".strip() if asked else None, design=design,
                        untested=missing, red=tests.code != 0,
                        unmet=unmet(design, tree_at(root, "origin/main"), now) if design else None,
                        ahead=int(git(root, "rev-list", "--count", "origin/main..HEAD")) > 0, spent=spent), tests.text)


def commit(root: pathlib.Path, message: str) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-q", "-F", "-", stdin=message)
    git(root, "push", "-q", "origin", "HEAD")


def attempt(root: pathlib.Path, name: str, step: Step[Out, Ctx, Chk, Files], ctx: Ctx, extra: str, model: Model | None) -> StepRecord:
    """Run a step once. Commit and push what it handed back, or its record alone; the record is in `ops/eng/runs/<request>/`."""
    runs = root / "ops" / "eng" / "runs" / name / f"{step.name}-{step.settings.model}-{now_et():%H%M%S}"
    with tempfile.TemporaryDirectory() as tmp:
        asked, message = pathlib.Path(tmp, "extra"), pathlib.Path(tmp, "message")
        asked.write_text(extra)
        rc = operate(step, ctx, Args(extra=str(asked), runs=str(runs), message=str(message), fix=False), model, root)
        rec = StepRecord.model_validate_json((runs / "record.jsonl").read_text())
        commit(root, message.read_text() if rc == 0 else render(Commit(type="chore", scope="eng", subject=f"the {step.name} step failed, record only",
                                                                       body=f"What went wrong, in the step's words: {(rec.error or '')[:600]}")))
    return rec


def designed(root: pathlib.Path, name: str, intent: str, model: Model | None) -> StepRecord:
    """The design, on the strongest model the login can use below Fable (`opus`); when the call fails because that model is unavailable, on `sonnet`. `DesignRecord.model` says which."""
    extra = request_text(intent, None, "", read_tree(root))
    rec = attempt(root, name, DESIGN, DesignCtx(name), extra, model)
    if rec.error and rec.error.startswith("model call failed") and re.search("model", rec.error[17:], re.I):
        rec = attempt(root, name, dataclasses.replace(DESIGN, settings=dataclasses.replace(DESIGN.settings, model="sonnet")), DesignCtx(name), extra, model)
    return rec


def give_up(branch: str, step: str, reason: str) -> int:
    said = f"{branch}: the {step} step gave up: {' '.join(reason.split())[:300]}"
    print(f"::error::{said}\n{said}" if os.environ.get('GITHUB_ACTIONS') else said)
    return 1


def land(root: pathlib.Path, branch: str) -> int:
    """Rebase on main, push to main through tools/push.py (the pre-push hook judges it), delete the request branch."""
    git(root, "fetch", "-q", "origin", "main")
    if run(root, "rebase", "origin/main").returncode:
        run(root, "rebase", "--abort")
        return give_up(branch, "land", "the rebase on main conflicts")
    git(root, "checkout", "-q", "-B", "main")
    pushed = subprocess.run([sys.executable, "tools/push.py"], cwd=root, capture_output=True, text=True)
    if pushed.returncode:
        return give_up(branch, "land", f"main was not updated (tools/push.py exit {pushed.returncode}): {(pushed.stdout + pushed.stderr)[-300:]}")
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
            case DoTest():
                step, rec = "test", attempt(root, name, TEST, TestCtx(read_tree(root), runner_in(root), state.design), request_text(intent, state.design, ""), model)
                spent = changed(spent, test=spent.test + 1)
            case DoCode():
                code = dataclasses.replace(CODE, settings=dataclasses.replace(CODE.settings, rounds=CODE_ROUNDS))
                step, rec = "code", attempt(root, name, code, CodeCtx(read_tree(root), True, runner_in(root), state.design),
                                            request_text(intent, state.design, failures(output) if state.red else state.unmet or ""), model)
                spent = changed(spent, code=spent.code + max(1, len(rec.attempts)))
            case Land():
                return land(root, branch)
            case GiveUp(step=why_step, reason=reason):
                return give_up(branch, why_step, reason)
            case _ as never:
                assert_never(never)
        if rec.error:
            return give_up(branch, step, rec.error)
