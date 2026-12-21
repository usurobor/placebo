"""Pure: the rules of a push to main, and what the tests decide. A rule is a function over a value; `decide` ends in a `match` over the tests."""
import re
from typing import assert_never

from core.commit import Commit, from_text
from kernel.commit.rules import unparsed
from kernel.push.shapes import Action, Allow, Green, Push, Pushed, Red, Refuse, Tests, Touch


def main_update(stdin: str) -> tuple[str, str] | None:
    """From git's pre-push input: (the commit pushed to main, main's old commit); None when main is not pushed."""
    rows = [row.split() for row in stdin.splitlines()]
    return next(((row[1], row[3]) for row in rows if row[2] == "refs/heads/main" and row[1].strip("0")), None)


def commits_fit_the_schema(p: Push) -> str | None:
    bad = unparsed(p.log, p.known)
    return "these commits do not fit the commit-message schema (core/_commit.py):\n" + "\n".join(bad) + "\nReword them (git commit --amend, or git rebase) and push again." if bad else None


RUN_FILE = re.compile(r"trials/([^/]+)/runs/[^/]+/calls\.jsonl")


def touches_of(lines: list[str]) -> tuple[Touch, ...]:
    """The files of one commit from `--name-status` lines (`S<tab>path`) and `--numstat` lines (`added<tab>deleted<tab>path`, `-` for a binary file)."""
    added = {p: 0 if a == "-" else int(a) for line in lines if line.count("\t") == 2 for a, _, p in (line.split("\t", 2),)}
    return tuple(Touch(status=s, path=p, added=added.get(p, 0)) for line in lines if line.count("\t") == 1 for s, _, p in (line.partition("\t"),))


def pushed_commits(log: str, files: str) -> tuple[Pushed, ...]:
    """The commits of a push with the files each changed. `log` is `git log --format=%h%x00%B%x01`; `files` is `git log --no-renames --name-status --format=%x01%h` followed by the same with `--numstat` (git prints only one of the two in a single call), over the same range."""
    messages = [(sha, message) for record in log.split("\x01") if (sha := record.strip().partition("\x00")[0]) for message in (record.strip().partition("\x00")[2],)]
    touched = [(lines[0], lines[1:]) for record in files.split("\x01") if (lines := record.strip().splitlines())]
    out = []
    for sha, message in messages:
        c = from_text(message)
        out.append(Pushed(sha=sha, type=c.type if isinstance(c, Commit) else None, scope=c.scope if isinstance(c, Commit) else None,
                          touches=touches_of([line for s, ls in touched if s == sha for line in ls])))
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


def pytest_fails(text: str) -> tuple[str, ...]:
    """The lines that tell a red pytest run: its FAILED and ERROR lines; when there are none, why: pytest is not installed, or it crashed."""
    if "No module named pytest" in text:
        return ("FAIL (pytest is not installed here: run `pip install pytest`, then push again)",)
    return tuple(line for line in text.splitlines() if line.startswith(("FAILED", "ERROR"))) or ("FAIL (pytest crashed)\n" + text[-500:],)


def decide(tests: Tests) -> Action:
    match tests:
        case Green():
            return Allow()
        case Red(fails=fails):
            return Refuse(reasons=("the tests fail:\n" + "\n".join(fails)[:2000],))
        case _:
            assert_never(tests)
