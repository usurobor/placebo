"""Pure: the rules of a push to main, and what to do about it. A rule is a function over a value; `decide` ends in a `match` over the tests."""
import re
from typing import assert_never

from ops.core.commit.pure import parse, render, unparsed
from ops.core.commit.shapes import Commit
from ops.core.push.shapes import Action, Allow, Fix, Green, Push, Pushed, Red, Refuse, Tests, Touch
from ops.core.rules import check
from ops.core.shapes import changed
from ops.core.step import Rejected


def main_update(stdin: str) -> tuple[str, str] | None:
    """From git's pre-push input: (the commit pushed to main, main's old commit); None when main is not pushed."""
    rows = [l.split() for l in stdin.splitlines()]
    return next(((l[1], l[3]) for l in rows if l[2] == "refs/heads/main" and l[1].strip("0")), None)


def commits_fit_the_schema(p: Push) -> str | None:
    bad = unparsed(p.log, p.known)
    return "these commits do not fit the commit-message schema (ops/core/commit/shapes.py):\n" + "\n".join(bad) + "\nReword them (git commit --amend, or git rebase) and push again." if bad else None


def fix_rounds_are_left(r: Red) -> str | None:
    return "the fix attempts are used up" if r.fixes_left < 1 else None


def failed_slug(test: str) -> str:
    """The part of a `failed/<ET date>-<slug>` branch name that stands for a failing test."""
    return test.removeprefix("test_")[:40]


def no_failed_branch_stands_for_this_test(r: Red) -> str | None:
    """A halted failure stays halted until its branch is cleared: no automatic attempt is made again for it."""
    slug = failed_slug(r.fails[0].split()[1]) if r.fails[0].split()[1:] else ""
    return next((f"the branch {b} already holds the failed attempts for this test; delete it, or fix the test, to try again" for b in r.failed_branches
                 if re.fullmatch(rf"failed/\d{{4}}-\d\d-\d\d-{re.escape(slug)}", b)), None)


def a_model_is_here(r: Red) -> str | None:
    return None if r.has_model else "there is no model here (no `claude` command or no CLAUDE_CODE_OAUTH_TOKEN)"


def head_is_the_pushed_commit_and_the_tree_is_clean(r: Red) -> str | None:
    return None if r.head_is_pushed and r.tree_is_clean else "the pushed commit is not HEAD, or the tree has uncommitted changes"


RUN_FILE = re.compile(r"trials/([^/]+)/runs/[^/]+/calls\.jsonl")


def touches_of(lines: list[str]) -> tuple[Touch, ...]:
    """The files of one commit from `--name-status` lines (`S<tab>path`) and `--numstat` lines (`added<tab>deleted<tab>path`, `-` for a binary file)."""
    added = {p: 0 if a == "-" else int(a) for l in lines if l.count("\t") == 2 for a, _, p in (l.split("\t", 2),)}
    return tuple(Touch(status=s, path=p, added=added.get(p, 0)) for l in lines if l.count("\t") == 1 for s, _, p in (l.partition("\t"),))


def pushed_commits(log: str, files: str) -> tuple[Pushed, ...]:
    """The commits of a push with the files each changed. `log` is `git log --format=%h%x00%B%x01`; `files` is `git log --no-renames --name-status --format=%x01%h` followed by the same with `--numstat` (git prints only one of the two in a single call), over the same range."""
    messages = [(sha, message) for record in log.split("\x01") if (sha := record.strip().partition("\x00")[0]) for message in (record.strip().partition("\x00")[2],)]
    touched = [(lines[0], lines[1:]) for record in files.split("\x01") if (lines := record.strip().splitlines())]
    out = []
    for sha, message in messages:
        c = parse(message, None)
        out.append(Pushed(sha=sha, type=c.type if isinstance(c, Commit) else None, scope=c.scope if isinstance(c, Commit) else None,
                          touches=touches_of([l for s, ls in touched if s == sha for l in ls])))
    return tuple(out)


def run_folders_are_not_edited(p: Push) -> str | None:
    """A commit may add files under a `runs/` folder; it may not modify or delete a file that exists there: a run folder is evidence. One exception, by path: a run folder's RESULTS.md and
    its charts (*.svg) are rendered from the records and may change (not be deleted).
    Run folders were removed from main once, on 2026-12-19, in commit 5dfd3fd518d366a8ce33909db0fb06e84869bff9: sixteen cut-down test runs, kept on branch test/runs-2026-12-18 at commit
    6cae372e104df1f92a41b92b9934a8057cf8a59f. That commit came before this rule and breaks it by design; the rule looks only at commits pushed after it."""
    bad = [f"{c.sha}: {t.status} {t.path}" for c in p.commits for t in c.touches
           if t.status != "A" and "runs" in t.path.split("/")[:-1] and not (t.status == "M" and (t.path.endswith("/RESULTS.md") or t.path.endswith(".svg")))]
    return "a commit changes or deletes a file under a runs/ folder, which is evidence (only RESULTS.md and charts may change):\n" + "\n".join(bad) if bad else None


def a_run_folder_comes_from_a_run_commit(p: Push) -> str | None:
    """A commit that adds the records of a trial run (`trials/<trial>/runs/<time>/calls.jsonl`) has type `run` and the trial's name as its scope, as the trial workflow writes it.
    This stops a run folder entering main under another type or another trial's name, by hand or by an agent. It does not stop a person who writes `run(<trial>):` on a commit of their own
    records: only the workflow's commit is made by the workflow, and git cannot tell the two apart."""
    bad = [f"{c.sha}: adds {t.path} as {c.type}({c.scope})" for c in p.commits for t in c.touches
           if t.status == "A" and (m := RUN_FILE.fullmatch(t.path)) and (c.type, c.scope) != ("run", m.group(1))]
    return "a run folder is added by a commit of type run with the trial's name as scope:\n" + "\n".join(bad) if bad else None


PUSH_RULES = (commits_fit_the_schema, run_folders_are_not_edited, a_run_folder_comes_from_a_run_commit)
FIX_BLOCKERS = (no_failed_branch_stands_for_this_test, fix_rounds_are_left, a_model_is_here, head_is_the_pushed_commit_and_the_tree_is_clean)


def decide(tests: Tests) -> Action:
    match tests:
        case Green():
            return Allow()
        case Red() as red:
            why = check(FIX_BLOCKERS, red)
            if not why:
                return Fix(red=red)
            return Refuse(reasons=("the tests fail on main:\n" + "\n".join(red.fails)[:2000], f"No fix was attempted: {'; '.join(r.reason for r in why)}."))
        case _:
            assert_never(tests)


def fix_message(fails: tuple[str, ...], answer: str | None, stderr: str) -> str:
    """The commit of a fix round: the eng operation's message with the failing tests in its body, or the record of a failed attempt."""
    listed = "\n".join(fails)[:600]
    c = parse(answer, None) if answer is not None else Rejected(" ".join(stderr.split())[:500] or "no reason given")
    if isinstance(c, Commit):
        return render(changed(c, type="fix", body=f"{listed}\n\n{c.body}"))
    return render(Commit(type="chore", scope="hooks", subject="failed attempt to fix a failing test", body=f"{listed}\n\nThe fix was rejected: {c.reason}"))
