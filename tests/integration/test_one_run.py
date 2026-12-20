"""No mocks: a real git repository with a bare remote, a fake `claude` that prints a real capture, and one run from start to end."""
import json
import pathlib
from collections.abc import Callable

import pytest

from core import execution, files, llm, start
from core._execution import State
from core.commit import Commit
from core.shape import Shape

from repos import ask, repository_with_remote, sh
from sandbox import script_claude

class Page(Shape):
    title: str


def fake_claude(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, result: str) -> None:
    script_claude(tmp_path, monkeypatch, [result])


def page_operation(message: Commit) -> Callable[[execution.Execution], execution.Succeeded]:
    def operation(this: execution.Execution) -> execution.Succeeded:
        answer = llm.generate("Give a title.\n\n" + llm.describe(Page), output=Page, model="haiku")
        if isinstance(answer, llm.Failed):
            raise execution.Fault(answer.reason)
        files.write("page.md", f"# {answer.value.title}\n")
        return execution.Succeeded(message=message)
    return operation


def wake(work: pathlib.Path, operation: Callable[[execution.Execution], execution.Succeeded], remote: str | None) -> start.Outcome:
    [outcome] = start.run_until_idle(start.Environment(root=str(work), remote=remote), lambda name: operation if name == "core" else None)
    return outcome


def names_in(root: pathlib.Path, rev: str) -> list[str]:
    return sh(root, "diff-tree", "--no-commit-id", "--name-only", "-r", rev).splitlines()


def test_one_run_lands_the_file_and_the_record_in_one_commit_in_the_remote(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    assert sh(work, "config", "core.hooksPath") == "kernel/hooks"      # the real commit-msg and pre-push hooks judge every commit and push below
    fake_claude(tmp_path, monkeypatch, '{"title": "Hello"}')
    request = ask(work, "core", "make a page")

    outcome = wake(work, page_operation(Commit(type="feat", scope="core", subject="a page with its title")), "origin")
    assert outcome.final_state is State.PUSHED and outcome.shown_reason is None

    assert sh(bare, "rev-parse", "main") == sh(work, "rev-parse", "HEAD")
    assert sh(bare, "show", "main:page.md") == "# Hello"
    assert sh(bare, "rev-list", "--count", "main") == "3"      # the start, the request, and ONE commit for the run: asked and answered are two commits
    assert sh(bare, "log", "-1", "--format=%s", "main") == "feat(core): a page with its title"      # the operation's message
    assert sorted(sh(bare, "diff-tree", "--no-commit-id", "--name-only", "-r", "--diff-filter=A", "main").splitlines()) == sorted(["page.md", outcome.record_path])      # the report and the record folder, together
    assert sh(bare, "diff-tree", "--no-commit-id", "--name-only", "-r", "--diff-filter=D", "main") == request and sh(bare, "ls-tree", "-r", "--name-only", "main", "--", request) == ""      # and the request is gone
    assert json.loads(sh(bare, "show", f"main:{outcome.record_path}").splitlines()[0])["request"] == "make a page"
    record = sh(bare, "show", f"main:{outcome.record_path}")
    assert [json.loads(l)["kind"] for l in record.splitlines()] == ["started", "called", "accepted", "wrote", "changed"]
    assert (work / outcome.record_path).read_text().strip() == record      # the committed record is the one on disk
    assert sh(work, "status", "--porcelain") == ""


def test_a_run_on_a_repository_with_no_remote_still_makes_its_one_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    fake_claude(tmp_path, monkeypatch, '{"title": "Hello"}')
    request = ask(work, "core", "")
    outcome = wake(work, page_operation(Commit(type="feat", scope="core", subject="a page with its title")), None)
    assert outcome.final_state is State.COMMITTED
    assert sh(work, "rev-list", "--count", "HEAD") == "3"
    assert sh(bare, "rev-list", "--count", "main") == "1"      # nothing was pushed
    assert sorted(names_in(work, "HEAD")) == sorted(["page.md", outcome.record_path, request])


def test_a_failure_commits_the_record_alone(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    fake_claude(tmp_path, monkeypatch, "not json at all")
    request = ask(work, "core", "")
    outcome = wake(work, page_operation(Commit(type="feat", scope="core", subject="never used")), "origin")
    assert outcome.final_state is State.PUSHED and outcome.shown_reason is not None
    assert sh(bare, "rev-list", "--count", "main") == "3"
    assert sh(bare, "log", "-1", "--format=%s", "main") == "chore(core): a run that committed nothing, record only"
    assert sorted(names_in(bare, "main")) == sorted([outcome.record_path, request])      # the record, and the removal of the request
    assert json.loads(sh(bare, "show", f"main:{outcome.record_path}").splitlines()[-1])["kind"] == "failed"
    assert sh(work, "status", "--porcelain") == ""


def test_a_commit_message_the_hook_refuses_fails_the_run_and_leaves_nothing_staged_or_written(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    bare, work = repository_with_remote(tmp_path)
    fake_claude(tmp_path, monkeypatch, '{"title": "Hello"}')
    request = ask(work, "core", "")
    outcome = wake(work, page_operation(Commit(type="run", scope="core", subject="a scope the repository does not hold")), "origin")
    assert outcome.final_state is State.PUSHED      # the record of the failed run is committed and pushed
    assert outcome.shown_reason is not None and "git commit of the change was refused" in outcome.shown_reason and "scope 'core' is not one of" in outcome.shown_reason
    assert not (work / "page.md").exists() and sh(work, "diff", "--cached", "--name-only") == "" and sh(work, "status", "--porcelain") == ""
    assert sh(work, "rev-list", "--count", "HEAD") == "3"      # the start, the request, and the record alone
    assert sorted(names_in(work, "HEAD")) == sorted([outcome.record_path, request])      # with the removal of the request
    assert [json.loads(l)["kind"] for l in sh(work, "show", f"HEAD:{outcome.record_path}").splitlines()] == ["started", "called", "accepted", "wrote", "changed", "failed"]


def operation_faulting(times: int, then_writes: dict[str, str]) -> Callable[[execution.Execution], execution.Succeeded]:
    """An operation that writes `stale.md` and faults the first `times` calls (and then writes `then_writes` and succeeds); a bug on call 2 when `times` is -1."""
    calls: list[int] = []
    def operation(this: execution.Execution) -> execution.Succeeded:
        calls.append(len(calls) + 1)
        if calls[-1] <= times:
            files.write("stale.md", f"call {calls[-1]}\n")
            raise execution.Fault(f"fault {calls[-1]}")
        if times == -1:
            if calls[-1] == 1:
                raise execution.Fault("fault 1")
            raise ValueError("it broke")
        for path, text in then_writes.items():
            files.write(path, text)
        return execution.Succeeded(message=Commit(type="feat", scope="core", subject="a page after faults"))
    return operation


def records_kinds(work: pathlib.Path, outcome: start.Outcome) -> list[str]:
    return [json.loads(l)["kind"] for l in sh(work, "show", f"HEAD:{outcome.record_path}").splitlines()]


def test_an_operation_that_faults_twice_and_then_succeeds_makes_one_commit_with_its_files_and_a_record_of_two_faults(tmp_path: pathlib.Path) -> None:
    bare, work = repository_with_remote(tmp_path)
    request = ask(work, "core", "")
    outcome = wake(work, operation_faulting(2, {"page.md": "# Hello\n"}), "origin")
    assert outcome.final_state is State.PUSHED and outcome.shown_reason is None and outcome.attempts == 3
    assert sh(bare, "rev-list", "--count", "main") == "3" and sh(bare, "log", "-1", "--format=%s", "main") == "feat(core): a page after faults"      # the start, the request, and one commit
    assert sorted(names_in(work, "HEAD")) == sorted(["page.md", outcome.record_path, request])      # the stale file of the faulted attempts is not in it
    assert records_kinds(work, outcome) == ["started", "wrote", "faulted", "wrote", "faulted", "wrote", "changed"]
    assert [json.loads(l)["reason"] for l in sh(work, "show", f"HEAD:{outcome.record_path}").splitlines() if '"faulted"' in l] == ["fault 1", "fault 2"]
    assert sh(work, "status", "--porcelain") == ""


def test_a_file_written_before_a_fault_leaves_no_trace_when_a_later_attempt_succeeds_without_it(tmp_path: pathlib.Path) -> None:
    bare, work = repository_with_remote(tmp_path)
    ask(work, "core", "")
    outcome = wake(work, operation_faulting(1, {"page.md": "# Hello\n"}), None)
    assert outcome.final_state is State.COMMITTED
    assert not (work / "stale.md").exists() and "stale.md" not in sh(work, "ls-files") and "stale.md" not in sh(work, "show", f"HEAD:{outcome.record_path}").splitlines()[-1]
    assert sh(work, "status", "--porcelain") == ""


def test_three_faults_end_in_the_record_only_commit_with_the_reason(tmp_path: pathlib.Path) -> None:
    bare, work = repository_with_remote(tmp_path)
    request = ask(work, "core", "")
    outcome = wake(work, operation_faulting(3, {}), "origin")
    reason = "3 attempts were made, and the last one met this fault: fault 3"
    assert outcome.final_state is State.PUSHED and outcome.shown_reason == reason
    assert sh(bare, "log", "-1", "--format=%s", "main") == "chore(core): a run that committed nothing, record only"
    assert sorted(names_in(work, "HEAD")) == sorted([outcome.record_path, request]) and not (work / "stale.md").exists()
    assert records_kinds(work, outcome) == ["started", "wrote", "faulted", "wrote", "faulted", "wrote", "failed"]
    assert json.loads(sh(work, "show", f"HEAD:{outcome.record_path}").splitlines()[-1])["reason"] == reason


def test_a_bug_on_the_second_attempt_is_not_tried_again(tmp_path: pathlib.Path) -> None:
    bare, work = repository_with_remote(tmp_path)
    ask(work, "core", "")
    outcome = wake(work, operation_faulting(-1, {}), "origin")
    assert outcome.final_state is State.PUSHED and outcome.shown_reason == "ValueError: it broke" and outcome.attempts == 2
    assert records_kinds(work, outcome) == ["started", "faulted", "failed"] and "Traceback" in json.loads(sh(work, "show", f"HEAD:{outcome.record_path}").splitlines()[-1])["reason"]
