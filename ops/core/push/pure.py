"""Pure: the rules of a push to main, and what to do about it. A rule is a function over a value; `decide` ends in a `match` over the tests."""
from typing import assert_never

from ops.core.commit.pure import parse, render, unparsed
from ops.core.commit.shapes import Commit
from ops.core.push.shapes import Action, Allow, Fix, Green, Push, Red, Refuse, Tests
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
    return "the fix rounds are used up" if r.fixes_left < 1 else None


def a_model_is_here(r: Red) -> str | None:
    return None if r.has_model else "there is no model here (no `claude` command or no CLAUDE_CODE_OAUTH_TOKEN)"


def head_is_the_pushed_commit_and_the_tree_is_clean(r: Red) -> str | None:
    return None if r.head_is_pushed and r.tree_is_clean else "the pushed commit is not HEAD, or the tree has uncommitted changes"


PUSH_RULES = (commits_fit_the_schema,)
FIX_BLOCKERS = (fix_rounds_are_left, a_model_is_here, head_is_the_pushed_commit_and_the_tree_is_clean)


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
    """The commit of a fix round: the code operation's message with the failing tests in its body, or the record of a failed attempt."""
    listed = "\n".join(fails)[:600]
    c = parse(answer, None) if answer is not None else Rejected(" ".join(stderr.split())[:500] or "no reason given")
    if isinstance(c, Commit):
        return render(changed(c, type="fix", body=f"{listed}\n\n{c.body}"))
    return render(Commit(type="chore", scope="hooks", subject="failed attempt to fix a failing test", body=f"{listed}\n\nThe fix was rejected: {c.reason}"))
