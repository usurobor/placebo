"""Git is the state: a request is a file in git, and the machine finds it. Real git with a real bare remote and a second person who pushes requests; only the operation is a function of the test."""
import pathlib

from core import execution, files, start
from core._execution import State
from core.commit import Commit

from repos import sh
from sandbox import ask_from, repository_sharing_a_remote

ANSWER = Commit(type="feat", scope="core", subject="an answer")


def files_of(root: pathlib.Path, rev: str) -> list[str]:
    return sh(root, "ls-tree", "-r", "--name-only", rev).split()


def test_a_request_pushed_by_someone_else_is_pulled_answered_and_pushed(tmp_path: pathlib.Path) -> None:
    bare, work, other = repository_sharing_a_remote(tmp_path, {"README.md": "hello\n"})
    request = ask_from(other, "op", "the first", "first.md")      # the machine has not seen it: it is in the remote only
    assert not (work / request).exists()
    seen: list[str] = []
    def op(this: execution.Execution) -> execution.Succeeded:
        seen.append(this.request)
        files.write("out.md", "done\n")
        return execution.Succeeded(message=ANSWER)
    [outcome] = start.run_until_idle(start.Environment(root=str(work), remote="origin"), lambda n: op)
    assert seen == ["the first"] and outcome.final_state is State.PUSHED and outcome.shown_reason is None
    assert sh(bare, "rev-parse", "main") == sh(work, "rev-parse", "HEAD")
    assert sh(bare, "show", "main:out.md") == "done" and request not in files_of(bare, "main")      # answered, and the request is gone
    assert sh(bare, "rev-list", "--count", "main") == "3"      # the start, the request, and the one commit of the answer


def test_a_request_pushed_while_a_run_is_going_makes_the_push_rebase_and_is_answered_in_the_same_waking(tmp_path: pathlib.Path) -> None:
    bare, work, other = repository_sharing_a_remote(tmp_path, {"README.md": "hello\n"})
    ask_from(other, "op", "the first", "a.md")
    seen: list[str] = []
    def op(this: execution.Execution) -> execution.Succeeded:
        seen.append(this.request)
        if len(seen) == 1:      # while the first request is being answered, someone else asks again
            ask_from(other, "op", "the second", "b.md")
        files.write(f"out-{len(seen)}.md", "done\n")
        return execution.Succeeded(message=ANSWER)
    outcomes = start.run_until_idle(start.Environment(root=str(work), remote="origin"), lambda n: op)
    assert seen == ["the first", "the second"] and [o.final_state for o in outcomes] == [State.PUSHED, State.PUSHED] and all(o.shown_reason is None for o in outcomes)
    assert sh(bare, "rev-parse", "main") == sh(work, "rev-parse", "HEAD")
    left = files_of(bare, "main")
    assert not [p for p in left if "/requests/" in p] and {"out-1.md", "out-2.md"} <= set(left)      # no request file is left in the remote
    assert sh(bare, "rev-list", "--count", "main") == "5"      # the start, two requests, two answers
