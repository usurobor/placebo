import json
import pathlib
import re
import subprocess
from unittest.mock import create_autospec

from collections.abc import Callable

import pytest

from core import _commit as commit, _execution as execution, _repo as repo
from core._rules import Rejected
from core._execution import AcceptedEntry, CalledEntry, Fault, ChangedEntry, RejectedEntry, Succeeded, WroteEntry, _CommittedEntry, _FailedEntry, _PublishedEntry, _StartedEntry
from infra import fs, git

import captured
from conftest import make_repo


def stub_git(monkeypatch: pytest.MonkeyPatch, **results: object) -> dict[str, object]:
    """The git calls that change a repository, replaced; reading it (files, head) and undoing a change stay real. A tuple of results is given one after the other."""
    stubs: dict[str, object] = {}
    for name, default in (("add", git.Done()), ("commit", git.Committed(sha="abc")), ("push", git.Done()), ("pull_rebase", git.Done())):
        r = results.get(name, default)
        stubs[name] = create_autospec(getattr(git, name), side_effect=list(r) if isinstance(r, tuple) else None, return_value=None if isinstance(r, tuple) else r)
        monkeypatch.setattr(git, name, stubs[name])
    return stubs


def request_for(name: str = "op", text: str = "do it", file: str = "a.md") -> execution._Request:
    return execution._Request(path=f"ops/{name}/requests/{file}", operation=name, text=text)


def life_of(root: pathlib.Path, remote: str | None = None, operations: str = "ops", operation: Callable[[execution.Execution], Succeeded] | None = None) -> execution._Life:
    return execution._Life(execution.Environment(root=str(root), remote=remote, operations=operations), lambda name: operation or failing("x"))


def started(tmp_path: pathlib.Path, name: str = "op", text: str = "do it") -> execution.Execution:
    """A run that has begun and whose operation has not been called: the machine is RUNNING and the record holds the started entry."""
    make_repo(tmp_path)
    found = execution._begin_the_run(life_of(tmp_path), execution._Said(request=request_for(name, text)))
    execution._state.set(execution.State.RUNNING)
    assert found.said.ex is not None
    return found.said.ex


def lines(ex: execution.Execution) -> list[dict[str, object]]:
    return [json.loads(l) for l in (pathlib.Path(ex.root) / ex.folder / "record.jsonl").read_text().splitlines()]


def test_a_run_begins_with_the_current_execution_and_its_first_entry(tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    assert execution.current() == ex
    assert ex.name == "op" and ex.root == str(tmp_path) and ex.request == "do it"
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{6}-[0-9a-f]{6}", ex.id) and ex.folder == f"ops/op/runs/{ex.id}"
    first = lines(ex)
    assert len(first) == 1 and first[0]["kind"] == "started" and first[0]["name"] == "op" and first[0]["request"] == "do it" and "at" in first[0]
    assert first[0]["request_path"] == "ops/op/requests/a.md"      # the started entry names the request file
    assert execution._entries() == (_StartedEntry(name="op", request="do it", request_path="ops/op/requests/a.md", at=execution._entries()[0].at),)


def test_an_operation_is_given_the_files_and_the_head_read_once_when_the_run_begins(tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    assert dict(ex.files) == {"README.md": "hello\n"}
    assert ex.head == subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
    (tmp_path / "README.md").write_text("changed later\n")
    assert execution.current().files["README.md"] == "hello\n"      # read once


def test_an_operation_is_given_its_own_files_by_path_from_its_folder_without_its_runs_and_requests(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path, {"README.md": "r", "ops/op/instruction.md": "do", "ops/op/sub/a.txt": "a", "ops/op/runs/x/record.jsonl": "{}", "ops/op/requests/a.md": "ask",
                         "ops/other/instruction.md": "not mine", "ops/opus/b.md": "not mine either"})
    found = execution._begin_the_run(life_of(tmp_path), execution._Said(request=request_for()))
    assert found.said.ex is not None and dict(found.said.ex.own_files) == {"instruction.md": "do", "sub/a.txt": "a"}
    with pytest.raises(TypeError):
        found.said.ex.own_files["x"] = "y"  # type: ignore[index]


def test_a_waking_in_a_folder_git_cannot_list_begins_no_run(tmp_path: pathlib.Path) -> None:
    with pytest.raises(RuntimeError, match="could not list the files"):
        execution.run_until_idle(execution.Environment(root=str(tmp_path), remote=None), lambda name: None)
    assert not (tmp_path / "ops").exists()


def test_the_id_is_in_us_eastern_time(tmp_path: pathlib.Path) -> None:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("America/New_York"))
    stamp = started(tmp_path).id[:17]
    assert abs((datetime.strptime(stamp, "%Y-%m-%d-%H%M%S").replace(tzinfo=ZoneInfo("America/New_York")) - now).total_seconds()) < 60


def test_two_starts_in_one_second_get_different_folders(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path)
    ids = {execution._begin_the_run(life_of(tmp_path), execution._Said(request=request_for())).said.ex.folder for _ in range(20)}  # type: ignore[union-attr]
    assert len(ids) == 20


def test_what_is_noted_is_read_back_equal_and_in_order(tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    made = (CalledEntry(receipt=captured.answered("x"), attempt=1), RejectedEntry(reason="no"), CalledEntry(receipt=captured.capture("bad-model"), attempt=2),
            CalledEntry(receipt=receipt_invalid(), attempt=1), AcceptedEntry(), WroteEntry(path="a", characters=1), ChangedEntry(paths=("a", "b")), _FailedEntry(reason="boom"))
    for e in made:
        execution.note(e)
    assert execution._entries()[1:] == made
    assert [e.kind for e in execution._entries()] == ["started", "called", "rejected", "called", "called", "accepted", "wrote", "changed", "failed"]


def receipt_invalid():  # type: ignore[no-untyped-def]
    return captured.receipt_of(0, "{}", "")


def test_the_file_is_whole_on_disk_after_every_note(tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    for i in range(5):
        execution.note(RejectedEntry(reason=f"r{i}"))
        text = (tmp_path / ex.folder / "record.jsonl").read_text()
        assert text.endswith("\n") and len(text.splitlines()) == i + 2 and all(json.loads(l) for l in text.splitlines())
    assert [p.name for p in (tmp_path / ex.folder).iterdir()] == ["record.jsonl"]


def test_current_with_none_started_says_to_call_start_first() -> None:
    with pytest.raises(LookupError, match="a run must begin first"):
        execution.current()


def changing(files: dict[str, str] | None = None, message: commit.Commit = commit.Commit(type="feat", scope="audit", subject="a result")) -> Callable[[execution.Execution], Succeeded]:
    """An operation that writes the files through core, then succeeds with the message."""
    def op(this: execution.Execution) -> Succeeded:
        for path, text in (files or {"AUDIT.md": "report\n"}).items():
            execution.write_file(path, text)
        return Succeeded(message=message)
    return op


Op = Callable[[execution.Execution], Succeeded]


def failing(reason: str) -> Op:
    """An operation that meets a fault of the outside world: it raises the one exception core gives for that."""
    def op(this: execution.Execution) -> Succeeded:
        raise Fault(reason)
    return op


def breaking(reason: str) -> Op:
    """An operation that has a bug: it raises something that is not a `Fault`."""
    def op(this: execution.Execution) -> Succeeded:
        raise ValueError(reason)
    return op


GAVE_UP = "3 attempts were made, and the last one met this fault: "


def repo_asked(tmp_path: pathlib.Path, *requests: tuple[str, str, str]) -> None:
    """A repository with one commit that holds README.md and the request files (operation, file name, text); by default one request for `op`."""
    make_repo(tmp_path, {"README.md": "hello\n", **{f"ops/{name}/requests/{file}": text for name, file, text in (requests or (("op", "a.md", "do it"),))}})


def wake(tmp_path: pathlib.Path, load: execution.Loader, remote: str | None = None) -> tuple[execution.Outcome, ...]:
    return execution.run_until_idle(execution.Environment(root=str(tmp_path), remote=remote), load)


def run_with(tmp_path: pathlib.Path, operation: Op, remote: str | None = None, name: str = "op") -> execution.Outcome:
    """Wake the machine on a repository with one request for `name`, whose operation is `operation`; the one outcome."""
    repo_asked(tmp_path, (name, "a.md", "do it"))
    [outcome] = wake(tmp_path, lambda n: operation if n == name else None, remote)
    return outcome


def kinds(outcome: execution.Outcome, tmp_path: pathlib.Path) -> list[str]:
    return [json.loads(l)["kind"] for l in (tmp_path / outcome.record_path).read_text().splitlines()]


def refused(why: str) -> git.Failed:
    return git.Failed(code=1, stderr=why)


def called(stub: object) -> list[tuple[object, ...]]:
    return [c.args for c in stub.call_args_list]  # type: ignore[attr-defined]


def staged(root: pathlib.Path) -> str:
    return subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=root, capture_output=True, text=True).stdout.strip()


def tracked(root: pathlib.Path) -> list[str]:
    return subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True).stdout.split()


def commits(root: pathlib.Path) -> int:
    return int(subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=root, capture_output=True, text=True).stdout)


# ---- the table, one row per test -----------------------------------------------------------------------------------

def test_row_idle_and_woken_pulls_when_there_is_a_remote_and_does_nothing_without_one(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    make_repo(tmp_path)
    pulled: list[object] = []
    monkeypatch.setattr(git, "pull_rebase", lambda root, remote: (pulled.append((execution._state.get(), root, remote)), git.Done())[1])
    wake(tmp_path, lambda n: None)
    assert pulled == []      # no remote: nothing is pulled
    wake(tmp_path, lambda n: None, remote="origin")
    assert pulled == [(execution.State.SYNCING, tmp_path, "origin")]      # on the move into SYNCING


def test_row_syncing_and_nothing_pending_is_idle_and_makes_no_commit(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path)
    before = commits(tmp_path)
    assert wake(tmp_path, lambda n: pytest.fail("no operation is asked")) == ()
    assert commits(tmp_path) == before and execution._state.get() is execution.State.IDLE


def test_row_syncing_and_the_pull_failed_ends_the_waking_with_that_said_and_runs_nothing(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch, pull_rebase=refused("no route to origin"))
    repo_asked(tmp_path)
    ran: list[str] = []
    [outcome] = wake(tmp_path, lambda n: (ran.append(n), failing("x"))[1], remote="origin")
    assert ran == [] and outcome.name == "" and outcome.final_state is execution.State.SYNCING and outcome.record_path == ""
    assert outcome.shown_reason == "git pull --rebase from origin failed: no route to origin"
    assert commits(tmp_path) == 1 and execution._state.get() is execution.State.IDLE


def test_row_syncing_and_a_request_is_pending_begins_a_run_with_the_request_text(tmp_path: pathlib.Path) -> None:
    seen: list[object] = []
    def op(this: execution.Execution) -> Succeeded:
        seen.append((execution._state.get(), this.request, this.name, [e.kind for e in execution._entries()], (tmp_path / this.folder / "record.jsonl").exists()))
        raise ValueError("x")
    repo_asked(tmp_path, ("op", "a.md", "the whole\ntext of it\n"))
    [outcome] = wake(tmp_path, lambda n: op)
    assert seen == [(execution.State.RUNNING, "the whole\ntext of it\n", "op", ["started"], True)]      # the request is the whole text of its file
    assert json.loads((tmp_path / outcome.record_path).read_text().splitlines()[0])["request_path"] == "ops/op/requests/a.md"


def test_pending_requests_are_taken_in_sorted_path_order_each_answered_by_one_commit_and_both_files_are_gone(tmp_path: pathlib.Path) -> None:
    repo_asked(tmp_path, ("op", "b.md", "second"), ("op", "a.md", "first"), ("other", "a.md", "third"))
    seen: list[str] = []
    def op(this: execution.Execution) -> Succeeded:
        seen.append(this.request)
        return changing({f"out-{len(seen)}.md": "x\n"})(this)
    outcomes = wake(tmp_path, lambda n: op)
    assert seen == ["first", "second", "third"] and [o.request_path for o in outcomes] == ["ops/op/requests/a.md", "ops/op/requests/b.md", "ops/other/requests/a.md"]
    assert all(o.shown_reason is None and o.final_state is execution.State.COMMITTED for o in outcomes)
    assert commits(tmp_path) == 4      # the start, and one commit for each request
    assert [p for p in tracked(tmp_path) if "/requests/" in p] == [] and not list(tmp_path.glob("ops/*/requests/*"))
    assert subprocess.run(["git", "log", "--format=%s", "-3"], cwd=tmp_path, capture_output=True, text=True).stdout.split("\n")[:3] == ["feat(audit): a result"] * 3


def test_row_running_and_success_returned_completes_the_record_removes_the_request_and_commits_once_the_files_the_run_wrote(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    seen: list[object] = []
    monkeypatch.setattr(git, "commit", lambda root, message: (seen.append((execution._state.get(), (tmp_path / "AUDIT.md").read_text(), kinds_now(), (tmp_path / "ops/audit/requests/a.md").exists())), git.Committed(sha="abc"))[1])
    def kinds_now() -> list[str]:
        return [e.kind for e in execution._entries()]
    def op(this: execution.Execution) -> Succeeded:
        execution.write_file("AUDIT.md", "first\n")
        execution.write_file("README.md", "rewritten\n")
        execution.write_file("AUDIT.md", "report\n")      # a file written twice is committed once
        return Succeeded(message=commit.Commit(type="feat", scope="audit", subject="a result"))
    out = run_with(tmp_path, op, name="audit")
    assert seen == [(execution.State.COMMITTING, "report\n", ["started", "wrote", "wrote", "wrote", "changed"], False)]      # the record is complete before the commit, the request file is gone
    folder = out.record_path.removesuffix("/record.jsonl")
    assert called(stubs["add"]) == [(tmp_path, ("AUDIT.md", "README.md", "ops/audit/requests/a.md", folder))]
    entries = [json.loads(l) for l in (tmp_path / out.record_path).read_text().splitlines()]
    assert entries[-1]["paths"] == ["AUDIT.md", "README.md"]      # the request is not a file the operation wrote
    assert [(e["path"], e["characters"]) for e in entries if e["kind"] == "wrote"] == [("AUDIT.md", 6), ("README.md", 10), ("AUDIT.md", 7)]


def test_a_run_that_writes_nothing_and_succeeds_commits_the_record_and_the_removal(tmp_path: pathlib.Path) -> None:
    out = run_with(tmp_path, lambda this: Succeeded(message=commit.Commit(type="feat", scope="audit", subject="nothing to write")), name="audit")
    assert out.final_state is execution.State.COMMITTED and commits(tmp_path) == 2 and tracked(tmp_path) == sorted(["README.md", out.record_path])


@pytest.mark.parametrize("fails", ["a fault", "an unexpected raise"])
def test_row_running_and_a_fault_or_an_unexpected_raise_writes_the_failed_entry_and_commits_the_record_alone_with_the_removal(fails: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    def op(this: execution.Execution) -> Succeeded:
        if fails == "an unexpected raise":
            raise ValueError("it broke")
        raise Fault("not today")
    out = run_with(tmp_path, op, name="audit")
    entry = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])
    assert out.final_state is execution.State.RECORDED
    if fails == "an unexpected raise":
        assert kinds(out, tmp_path) == ["started", "failed"]      # a bug is not tried again
        assert out.shown_reason == "ValueError: it broke" and "Traceback" in entry["reason"] and "ValueError: it broke" in entry["reason"]      # the record keeps the traceback, the person the short text
    else:
        assert kinds(out, tmp_path) == ["started", "faulted", "faulted", "failed"]      # the third fault ends the run
        assert out.shown_reason == GAVE_UP + "not today" and entry["reason"] == GAVE_UP + "not today" and "Traceback" not in entry["reason"]      # no traceback for a fault
    folder = out.record_path.removesuffix("/record.jsonl")
    assert called(stubs["add"]) == [(tmp_path, ("ops/audit/requests/a.md", folder))] and stubs["commit"].call_count == 1  # type: ignore[attr-defined]
    assert not (tmp_path / "ops/audit/requests/a.md").exists()
    (root, message), = called(stubs["commit"])
    assert root == tmp_path and not isinstance(commit.from_text(str(message)), Rejected) and str(message).startswith("chore(audit): a run that committed nothing, record only")


def faulting_then(times: int, then: Op, seen: list[object] | None = None) -> Op:
    """An operation that writes a file and raises a fault the first `times` calls, and then does `then`. `seen` collects what each call was given."""
    calls = 0
    def op(this: execution.Execution) -> Succeeded:
        nonlocal calls
        calls += 1
        if seen is not None:
            seen.append((this, execution._state.get(), tuple(e.kind for e in execution._entries())))
        if calls <= times:
            execution.write_file("README.md", f"written by call {calls}\n")
            execution.write_file(f"only-{calls}.md", "x\n")
            raise Fault(f"fault {calls}")
        return then(this)
    return op


def test_the_most_attempts_in_a_run_is_three() -> None:
    assert execution.MOST_ATTEMPTS_IN_A_RUN == 3


def test_row_running_and_a_fault_with_attempts_left_puts_back_the_files_notes_the_fault_and_calls_the_operation_again(tmp_path: pathlib.Path) -> None:
    seen: list[object] = []
    out = run_with(tmp_path, faulting_then(2, changing(), seen), name="audit")
    assert [(state, kinds_then) for _, state, kinds_then in seen] == [(execution.State.RUNNING, ("started",)), (execution.State.RUNNING, ("started", "wrote", "wrote", "faulted")),
                                                                       (execution.State.RUNNING, ("started", "wrote", "wrote", "faulted", "wrote", "wrote", "faulted"))]      # each call is made in RUNNING, after the fault was noted
    faulted = [json.loads(l) for l in (tmp_path / out.record_path).read_text().splitlines() if '"faulted"' in l]
    assert [(e["reason"], e["attempt"]) for e in faulted] == [("fault 1", 1), ("fault 2", 2)]
    assert out.final_state is execution.State.COMMITTED and out.shown_reason is None and out.attempts == 3


def test_row_running_and_a_fault_with_attempts_left_gives_the_operation_the_same_things_each_time(tmp_path: pathlib.Path) -> None:
    seen: list[object] = []
    run_with(tmp_path, faulting_then(2, changing(), seen), name="audit")
    [first, second, third] = [this for this, _, _ in seen]  # type: ignore[misc]
    assert first == second == third      # the same id, files, own files, head, request and start time: nothing says which attempt it is


def test_row_running_and_the_third_fault_goes_to_failed_with_the_reason_of_three_attempts(tmp_path: pathlib.Path) -> None:
    out = run_with(tmp_path, faulting_then(3, changing()), name="audit")
    assert out.final_state is execution.State.RECORDED and out.attempts == 3
    assert out.shown_reason == "3 attempts were made, and the last one met this fault: fault 3"
    assert kinds(out, tmp_path) == ["started", "wrote", "wrote", "faulted", "wrote", "wrote", "faulted", "wrote", "wrote", "failed"]
    assert json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["reason"] == out.shown_reason
    assert (tmp_path / "README.md").read_text() == "hello\n" and tracked(tmp_path) == sorted(["README.md", out.record_path]) and commits(tmp_path) == 2


def test_row_running_and_a_bug_on_the_second_attempt_is_not_tried_again(tmp_path: pathlib.Path) -> None:
    calls: list[int] = []
    def op(this: execution.Execution) -> Succeeded:
        calls.append(len(calls) + 1)
        if len(calls) == 1:
            raise Fault("fault 1")
        raise ValueError("it broke")
    out = run_with(tmp_path, op, name="audit")
    assert calls == [1, 2] and kinds(out, tmp_path) == ["started", "faulted", "failed"]
    assert out.shown_reason == "ValueError: it broke" and "Traceback" in json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["reason"] and out.attempts == 2


def test_a_file_written_by_an_attempt_that_faulted_is_not_committed_when_a_later_attempt_succeeds_without_it(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    seen_by_the_next: list[bool] = []
    def later(this: execution.Execution) -> Succeeded:
        seen_by_the_next.append((tmp_path / "only-1.md").exists() or (tmp_path / "only-2.md").exists() or (tmp_path / "README.md").read_text() != "hello\n")
        execution.write_file("AUDIT.md", "report\n")
        return Succeeded(message=commit.Commit(type="feat", scope="audit", subject="a result"))
    out = run_with(tmp_path, faulting_then(2, later), name="audit")
    assert seen_by_the_next == [False]      # when it began, nothing of the earlier attempts was left
    folder = out.record_path.removesuffix("/record.jsonl")
    assert called(stubs["add"]) == [(tmp_path, ("AUDIT.md", "ops/audit/requests/a.md", folder))]
    assert json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["paths"] == ["AUDIT.md"]


def test_a_failed_run_removes_its_request_in_the_record_only_commit(tmp_path: pathlib.Path) -> None:
    out = run_with(tmp_path, failing("not today"), name="audit")
    assert commits(tmp_path) == 2 and tracked(tmp_path) == sorted(["README.md", out.record_path])
    files = subprocess.run(["git", "show", "--name-status", "--format=%s", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.split("\n")
    assert files[0] == "chore(audit): a run that committed nothing, record only" and f"A\t{out.record_path}" in files and "D\tops/audit/requests/a.md" in files


def test_an_operation_that_returns_neither_a_change_nor_a_failure_is_a_failed_run(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch)
    out = run_with(tmp_path, lambda this: None)  # type: ignore[arg-type,return-value]
    assert out.final_state is execution.State.RECORDED and out.shown_reason is not None and "unreachable" in out.shown_reason


def test_row_committing_and_the_commit_made_is_committed_and_the_machine_goes_on_without_a_push_when_there_is_no_remote(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    states: list[object] = []
    monkeypatch.setattr(git, "pull_rebase", lambda *a: (states.append(execution._state.get()), git.Done())[1])
    out = run_with(tmp_path, changing())
    assert out.final_state is execution.State.COMMITTED and out.shown_reason is None
    assert called(stubs["commit"]) == [(tmp_path, "feat(audit): a result\n")]      # the operation's message, rendered
    stubs["push"].assert_not_called()  # type: ignore[attr-defined]
    assert states == [] and execution._state.get() is execution.State.IDLE      # no remote: nothing was pulled either


@pytest.mark.parametrize("which", ["add", "commit"])
def test_row_committing_and_the_commit_refused_unstages_and_restores_then_fails_and_commits_the_record_alone(which: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    repo_asked(tmp_path, ("audit", "a.md", "do it"))
    real_add = git.add
    stubs = stub_git(monkeypatch, commit=(refused("hook said no"), git.Committed(sha="abc")) if which == "commit" else git.Committed(sha="abc"))
    if which == "add":      # the real add stages the files and the folder; the refusal comes after
        monkeypatch.setattr(git, "add", lambda root, paths: (real_add(root, paths), refused("pathspec"))[1] if "AUDIT.md" in paths else git.Done())
    [out] = wake(tmp_path, lambda n: changing({"AUDIT.md": "report\n", "README.md": "rewritten\n"}))
    assert out.final_state is execution.State.RECORDED and out.shown_reason is not None
    assert f"git {which} of the change was refused: " + ("hook said no" if which == "commit" else "pathspec") in out.shown_reason
    assert staged(tmp_path) == "" and not (tmp_path / "AUDIT.md").exists() and (tmp_path / "README.md").read_text() == "hello\n"      # nothing staged, every file put back as it was
    assert kinds(out, tmp_path) == ["started", "wrote", "wrote", "changed", "failed"]
    last = called(stubs["commit"])[-1]
    assert str(last[1]).startswith("chore(audit): a run that committed nothing, record only")      # the record alone
    if which == "commit":
        assert len(called(stubs["commit"])) == 2


def test_a_message_that_breaks_the_schema_fails_the_run_like_a_refused_commit_and_leaves_no_file_behind(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    out = run_with(tmp_path, changing(message=commit.Commit(type="feat", subject="x" * 80)))
    assert out.final_state is execution.State.RECORDED and out.shown_reason is not None and "the commit message was refused" in out.shown_reason and "first_line_fits" in out.shown_reason
    assert not (tmp_path / "AUDIT.md").exists() and kinds(out, tmp_path) == ["started", "wrote", "failed"]
    assert [c[1] for c in called(stubs["commit"])] == ["chore(op): a run that committed nothing, record only\n"]      # the record alone


def test_stored_records_fit_the_entry_shape() -> None:
    root = pathlib.Path(__file__).resolve().parents[2]
    first_lines = [p.read_text().splitlines()[0] for p in sorted((root / "ops").glob("*/runs/*/record.jsonl"))]
    started = [l for l in first_lines if '"kind":"started"' in l]
    assert started
    for line in started:
        execution._ENTRY.validate_json(line)


def test_row_committing_and_the_commit_refused_says_what_could_not_be_undone(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch, commit=(refused("hook said no"), git.Committed(sha="abc")))
    monkeypatch.setattr(git, "unstage", lambda root, paths: refused("index locked"))
    monkeypatch.setattr(repo, "put_back", lambda root, paths: "cannot restore README.md")
    out = run_with(tmp_path, changing())
    assert out.shown_reason is not None and "hook said no" in out.shown_reason and "could not all be undone: index locked; cannot restore README.md" in out.shown_reason


@pytest.mark.parametrize("remote", [None, "origin"])
def test_row_failed_and_the_record_committed_is_recorded_and_pushes_only_with_a_remote(remote: str | None, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    states: list[object] = []
    monkeypatch.setattr(git, "push", lambda *a: (states.append(execution._state.get()), git.Done())[1])
    out = run_with(tmp_path, breaking("no"), remote=remote)
    assert stubs["commit"].call_count == 1  # type: ignore[attr-defined]      # committed whether or not there is a remote
    assert out.final_state is (execution.State.PUSHED if remote else execution.State.RECORDED)
    assert states == ([execution.State.RECORDED] if remote else [])      # the push comes after the commit


@pytest.mark.parametrize("which", ["add", "commit", "message"])
def test_row_failed_and_the_record_not_committed_puts_the_request_back_notes_it_in_the_uncommitted_record_and_ends_the_waking(which: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, **({} if which == "message" else {which: refused(f"{which} refused")}))
    out = run_with(tmp_path, breaking("no"), remote="origin", name="Not A Scope" if which == "message" else "op")
    last = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])
    assert out.final_state is execution.State.FAILED and kinds(out, tmp_path) == ["started", "failed", "failed"]
    assert out.shown_reason is not None and out.shown_reason.startswith("ValueError: no; ") and last["reason"] in out.shown_reason
    assert (f"{which} refused" in last["reason"]) if which != "message" else ("commit message cannot be made" in last["reason"])
    stubs["push"].assert_not_called()  # type: ignore[attr-defined]      # nothing was committed, so nothing is pushed
    if which == "message":
        stubs["commit"].assert_not_called()  # type: ignore[attr-defined]
    assert (tmp_path / ("ops/Not A Scope" if which == "message" else "ops/op") / "requests/a.md").read_text() == "do it" and staged(tmp_path) == ""      # a crash loses nothing: the request is still there
    assert execution._state.get() is execution.State.IDLE


def test_a_request_file_that_cannot_be_put_back_is_said_in_the_record(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch, commit=refused("commit refused"))
    monkeypatch.setattr(repo, "put_back", lambda root, paths: "cannot restore it" if paths == ("ops/op/requests/a.md",) else None)
    out = run_with(tmp_path, breaking("no"))
    assert json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["reason"].endswith("(and the request file could not be put back: cannot restore it)")


@pytest.mark.parametrize("from_a_change", [True, False])
def test_row_committed_or_recorded_and_push_accepted_first_time_is_pushed_and_the_machine_syncs_again(from_a_change: bool, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    out = run_with(tmp_path, (changing()) if from_a_change else failing("no"), remote="origin")
    assert out.final_state is execution.State.PUSHED
    stubs["push"].assert_called_once_with(tmp_path, "origin", "HEAD")  # type: ignore[attr-defined]
    assert stubs["pull_rebase"].call_count == 2  # type: ignore[attr-defined]      # the waking's own sync, and the sync after the push that found nothing more


def test_a_push_accepted_after_one_rebase_is_pushed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=(refused("fetch first"), git.Done()))
    out = run_with(tmp_path, changing(), remote="origin")
    assert out.final_state is execution.State.PUSHED and out.shown_reason is None
    assert stubs["pull_rebase"].call_count == 3 and stubs["push"].call_count == 2  # type: ignore[attr-defined]      # sync, the rebase, sync


@pytest.mark.parametrize("from_a_change", [True, False])
def test_row_committed_or_recorded_and_push_refused_twice_ends_the_waking_without_a_third_try(from_a_change: bool, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=(refused("first"), refused("second")))
    out = run_with(tmp_path, (changing()) if from_a_change else breaking("no"), remote="origin")
    assert out.final_state is execution.State.PUSH_REFUSED and out.shown_reason == ("the push was refused twice" if from_a_change else "ValueError: no; the push was refused twice")
    assert stubs["push"].call_count == 2 and stubs["pull_rebase"].call_count == 2  # type: ignore[attr-defined]      # sync, one rebase, and no sync after
    assert kinds(out, tmp_path)[-1] == ("changed" if from_a_change else "failed")      # nothing is written after the commit
    assert execution._state.get() is execution.State.IDLE


def test_a_push_refused_when_the_rebase_fails_ends_the_waking_without_another_push_and_says_why(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=refused("fetch first"), pull_rebase=(git.Done(), refused("conflict")))
    out = run_with(tmp_path, changing(), remote="origin")
    assert out.final_state is execution.State.PUSH_REFUSED and out.shown_reason == "the push was refused and the rebase failed: conflict"
    assert stubs["push"].call_count == 1  # type: ignore[attr-defined]


def test_row_syncing_and_a_request_names_no_operation_is_answered_by_one_commit_that_removes_it_and_says_why(tmp_path: pathlib.Path) -> None:
    repo_asked(tmp_path, ("nothing", "a.md", "hello?"))
    [out] = wake(tmp_path, lambda n: None)
    assert out.name == "nothing" and out.record_path == "" and out.final_state is execution.State.DECLINED
    assert out.shown_reason == "ops/nothing/requests/a.md asks for the operation 'nothing', which does not exist under ops/"
    assert commits(tmp_path) == 2 and tracked(tmp_path) == ["README.md"] and not (tmp_path / "ops" / "nothing" / "runs").exists()      # no folder is made for an operation that does not exist
    message = subprocess.run(["git", "log", "-1", "--format=%B"], cwd=tmp_path, capture_output=True, text=True).stdout
    assert message.startswith("chore(core): remove a request that names no operation\n\nops/nothing/requests/a.md asks for the operation 'nothing'")
    assert not isinstance(commit.from_text(message.strip()), Rejected)


def test_a_declined_request_is_pushed_and_the_machine_goes_on_to_the_next_request(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    repo_asked(tmp_path, ("a", "a.md", "x"), ("op", "a.md", "y"))
    outcomes = wake(tmp_path, lambda n: failing("x") if n == "op" else None, remote="origin")
    assert [(o.name, o.final_state) for o in outcomes] == [("a", execution.State.PUSHED), ("op", execution.State.PUSHED)]
    assert stubs["push"].call_count == 2  # type: ignore[attr-defined]


@pytest.mark.parametrize("which", ["add", "commit"])
def test_row_declining_and_the_removal_not_committed_puts_the_request_back_and_ends_the_waking(which: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    real_add = git.add
    stub_git(monkeypatch, **{which: refused(f"{which} refused")})
    if which == "commit":
        monkeypatch.setattr(git, "add", real_add)
    repo_asked(tmp_path, ("nothing", "a.md", "hello?"), ("nothing", "b.md", "again"))
    [out] = wake(tmp_path, lambda n: None)      # the second request is not tried: the waking has ended
    assert out.name == "nothing" and out.final_state is execution.State.DECLINING and out.shown_reason is not None and f"git {which} of its removal failed: {which} refused" in out.shown_reason
    assert (tmp_path / "ops/nothing/requests/a.md").read_text() == "hello?" and staged(tmp_path) == "" and execution._state.get() is execution.State.IDLE


def test_a_request_that_cannot_be_answered_is_not_retried_forever_within_one_waking(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every commit is refused: the change cannot be committed and neither can the record, so the request file stays. The waking ends after one try."""
    stub_git(monkeypatch, commit=refused("hook said no"))
    repo_asked(tmp_path, ("op", "a.md", "x"), ("op", "b.md", "y"))
    calls: list[str] = []
    [out] = wake(tmp_path, lambda n: (lambda this: (calls.append(this.request), changing()(this))[1]))
    assert calls == ["x"] and out.final_state is execution.State.FAILED
    assert (tmp_path / "ops/op/requests/a.md").exists() and (tmp_path / "ops/op/requests/b.md").exists()


def test_a_request_whose_push_is_always_refused_is_answered_once_and_the_next_waking_finds_the_rest(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=refused("no"))
    repo_asked(tmp_path, ("op", "a.md", "x"), ("op", "b.md", "y"))
    calls: list[str] = []
    [out] = wake(tmp_path, lambda n: (lambda this: (calls.append(this.request), changing()(this))[1]), remote="origin")
    assert calls == ["x"] and out.final_state is execution.State.PUSH_REFUSED and stubs["push"].call_count == 2  # type: ignore[attr-defined]


def test_the_table_has_the_rows_that_the_architecture_names() -> None:
    doc = (pathlib.Path(__file__).resolve().parents[2] / "ARCHITECTURE.md").read_text()
    table = doc[doc.index("| From | Event | To | Effect of the move |"):doc.index("`COMMITTED` means")]
    froms = [re.findall(r"`(\w+)`", row.split("|")[1]) for row in table.splitlines()[2:] if row.startswith("|")]
    assert sum(len(f) for f in froms) == len(execution._TRANSITIONS) == 27      # one row of the table, or one state of a row that several share, for each move in the code
    assert {s for f in froms for s in f} == {s.name for s, _ in execution._TRANSITIONS}


# ---- what is not in the table ---------------------------------------------------------------------------------------

def test_a_pair_that_is_not_in_the_table_raises() -> None:
    with pytest.raises(LookupError, match="PUSHED has no move for the event COMMIT_MADE"):
        execution._after(execution.State.PUSHED, execution._Event.COMMIT_MADE)
    with pytest.raises(LookupError, match="IDLE has no move for the event PUSH_ACCEPTED"):
        execution._after(execution.State.IDLE, execution._Event.PUSH_ACCEPTED)


@pytest.mark.parametrize("state", [s for s in execution.State if s is not execution.State.RUNNING])
def test_a_write_to_the_record_outside_running_raises_and_leaves_the_file_alone(state: execution.State, tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    before = (tmp_path / ex.folder / "record.jsonl").read_text()
    execution._state.set(state)
    with pytest.raises(RuntimeError, match=f"cannot write to its record: it is {state.name}"):
        execution.note(RejectedEntry(reason="late"))
    assert (tmp_path / ex.folder / "record.jsonl").read_text() == before


def test_a_write_before_any_run_begins_raises(tmp_path: pathlib.Path) -> None:
    with pytest.raises(LookupError):
        execution.note(AcceptedEntry())


def test_a_write_when_a_run_is_current_but_the_machine_has_no_state_raises(tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    execution._state.set(None)
    with pytest.raises(RuntimeError, match="it is not begun"):
        execution.note(AcceptedEntry())


def test_an_operation_that_writes_after_it_has_returned_cannot_reach_the_record(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch)
    out = run_with(tmp_path, changing())
    execution._state.set(execution.State.COMMITTED)
    with pytest.raises(RuntimeError, match="COMMITTED"):
        execution.note(AcceptedEntry())
    assert kinds(out, tmp_path) == ["started", "wrote", "changed"]


@pytest.mark.parametrize("old", [_CommittedEntry(paths=("AUDIT.md",)), _PublishedEntry(paths=("AUDIT.md",))])
def test_a_record_stored_with_the_old_kinds_committed_and_published_still_reads(old: _CommittedEntry) -> None:
    assert execution._ENTRY.validate_json(old.model_dump_json()) == old and f'"kind":"{old.kind}"' in old.model_dump_json()


def test_a_started_entry_stored_before_requests_were_files_still_reads() -> None:
    old = '{"at":"2026-12-20T10:00:00Z","kind":"started","name":"audit","request":"do it"}'
    assert execution._ENTRY.validate_json(old) == _StartedEntry(name="audit", request="do it", request_path="", at=execution._ENTRY.validate_json(old).at)


def test_no_write_to_the_record_follows_its_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    events: list[str] = []
    real_write = fs.write
    monkeypatch.setattr(fs, "write", lambda path, text: (events.append(f"write {path.name}"), real_write(path, text))[1])
    stub_git(monkeypatch)
    monkeypatch.setattr(git, "commit", lambda root, message: (events.append("commit"), git.Committed(sha="abc"))[1])
    run_with(tmp_path, changing(), remote="origin")
    assert events.count("commit") == 1 and "write record.jsonl" not in events[events.index("commit"):]


def test_the_folder_of_a_record_comes_from_the_operations_folder_of_the_environment_and_the_name(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path, {"README.md": "x\n", "elsewhere/mine/requests/a.md": "go"})
    [out] = execution.run_until_idle(execution.Environment(root=str(tmp_path), remote=None, operations="elsewhere"), lambda n: failing("x"))
    assert out.record_path.startswith("elsewhere/mine/runs/") and not (tmp_path / "ops").exists() and tracked(tmp_path) == sorted(["README.md", out.record_path])


def test_only_files_named_like_a_request_of_an_operation_are_requests() -> None:
    files = {p: p for p in ("ops/a/requests/x.md", "ops/a/requests/y.txt", "ops/a/requests/sub/z.md", "ops/a/runs/r/requests/x.md", "ops/requests/x.md", "ops/a/REQUEST.md", "opsX/a/requests/x.md", "ops/b/requests/x.md")}
    assert [r.path for r in execution._requests(files, "ops")] == ["ops/a/requests/x.md", "ops/b/requests/x.md"]
    assert [(r.operation, r.text) for r in execution._requests(files, "ops")] == [("a", "ops/a/requests/x.md"), ("b", "ops/b/requests/x.md")]
    assert [r.path for r in execution._requests({"a.b/c/requests/x.md": ""}, "a.b")] == ["a.b/c/requests/x.md"] and execution._requests({"aXb/c/requests/x.md": ""}, "a.b") == ()


# ---- what an operation writes -----------------------------------------------------------------------------------

def test_a_write_puts_the_text_in_the_file_notes_it_in_the_record_and_remembers_the_path(tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    execution.write_file("docs/a.md", "text\n")
    execution.write_file("./docs/../docs/a.md", "more\n")      # the same file, written from the root again
    assert (tmp_path / "docs/a.md").read_text() == "more\n" and execution._written() == ("docs/a.md",)
    assert lines(ex)[1:] == [{"at": lines(ex)[1]["at"], "kind": "wrote", "path": "docs/a.md", "characters": 5}, {"at": lines(ex)[2]["at"], "kind": "wrote", "path": "docs/a.md", "characters": 5}]


@pytest.mark.parametrize("path", ["../outside.md", "/etc/placebo.md", "a/../../outside.md", ".", "", "runs/x.md", "ops/audit/runs/2026/record.jsonl", "ops/audit/requests/a.md",
                                  "requests/a.md", ".git/hooks/pre-push", "a/.git/config", ".git"])
def test_a_write_outside_the_repository_or_under_git_runs_or_requests_is_refused_and_writes_nothing(path: str, tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    before = (tmp_path / ex.folder / "record.jsonl").read_text()
    with pytest.raises(ValueError):
        execution.write_file(path, "x")
    assert (tmp_path / ex.folder / "record.jsonl").read_text() == before and sorted(p.name for p in tmp_path.iterdir()) == [".git", "README.md", "ops"]
    assert not (tmp_path.parent / "outside.md").exists()


def test_a_link_that_leaves_the_repository_is_outside_it(tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    (tmp_path / "out").symlink_to(tmp_path.parent)
    with pytest.raises(ValueError, match="outside the repository"):
        execution.write_file("out/x.md", "x")
    assert not (tmp_path.parent / "x.md").exists()


def test_a_file_named_runs_or_requests_is_not_a_folder_and_may_be_written(tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    execution.write_file("notes/runs", "x")
    assert execution._written() == ("notes/runs",)


@pytest.mark.parametrize("state", [s for s in execution.State if s is not execution.State.RUNNING])
def test_a_write_outside_running_raises_and_writes_nothing(state: execution.State, tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    execution._state.set(state)
    with pytest.raises(RuntimeError, match=f"cannot write to a file: it is {state.name}"):
        execution.write_file("a.md", "x")
    assert not (tmp_path / "a.md").exists()


def test_a_write_before_any_run_has_begun_raises() -> None:
    with pytest.raises(LookupError, match="a run must begin first"):
        execution.write_file("a.md", "x")


@pytest.mark.parametrize("fails", ["a fault", "an unexpected raise"])
def test_a_run_that_writes_and_then_fails_leaves_every_file_as_it_was_and_commits_the_record_alone(fails: str, tmp_path: pathlib.Path) -> None:
    def op(this: execution.Execution) -> Succeeded:
        execution.write_file("README.md", "rewritten\n")      # a tracked file
        execution.write_file("new/AUDIT.md", "report\n")      # a new file
        if fails == "an unexpected raise":
            raise ValueError("it broke")
        raise Fault("not today")
    out = run_with(tmp_path, op, name="audit")
    once = ["wrote", "wrote"]
    assert out.final_state is execution.State.RECORDED and kinds(out, tmp_path) == (["started", *once, "failed"] if fails == "an unexpected raise" else ["started", *once, "faulted", *once, "faulted", *once, "failed"])
    assert (tmp_path / "README.md").read_text() == "hello\n" and not (tmp_path / "new/AUDIT.md").exists() and staged(tmp_path) == ""
    assert tracked(tmp_path) == sorted(["README.md", out.record_path]) and commits(tmp_path) == 2
    show = subprocess.run(["git", "show", "--name-status", "--format=%s", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.split("\n")
    assert show[0] == "chore(audit): a run that committed nothing, record only" and f"A\t{out.record_path}" in show and "D\tops/audit/requests/a.md" in show and len(show) == 5


def test_files_that_cannot_be_put_back_after_a_failure_are_said_in_the_record_and_to_the_person(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(repo, "put_back", lambda root, paths: "cannot restore README.md")
    def op(this: execution.Execution) -> Succeeded:
        execution.write_file("README.md", "rewritten\n")
        raise Fault("not today")
    out = run_with(tmp_path, op, name="audit")
    assert out.shown_reason == "not today; cannot restore README.md"
    assert json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["reason"] == "not today (and the files it wrote could not all be put back: cannot restore README.md)"


def test_a_commit_the_hook_refuses_undoes_the_files_the_run_wrote_and_commits_the_record_alone(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    repo_asked(tmp_path, ("audit", "a.md", "do it"))
    real_commit = git.commit
    monkeypatch.setattr(git, "commit", lambda root, message: refused("hook said no") if "a result" in message else real_commit(root, message))
    def op(this: execution.Execution) -> Succeeded:
        execution.write_file("README.md", "rewritten\n")
        execution.write_file("AUDIT.md", "report\n")
        return Succeeded(message=commit.Commit(type="feat", scope="audit", subject="a result"))
    [out] = wake(tmp_path, lambda n: op)
    assert out.final_state is execution.State.RECORDED and out.shown_reason is not None and "hook said no" in out.shown_reason
    assert (tmp_path / "README.md").read_text() == "hello\n" and not (tmp_path / "AUDIT.md").exists() and staged(tmp_path) == "" and commits(tmp_path) == 2


@pytest.mark.parametrize("refusal", ["message", "add", "commit"])
def test_a_refused_commit_hands_on_its_reason_to_be_written_and_shown(refusal: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ex = started(tmp_path)
    stub_git(monkeypatch, **({} if refusal == "message" else {refusal: refused(f"{refusal} said no")}))
    message = commit.Commit(type="feat", subject="x" * 80 if refusal == "message" else "a result")
    found = execution._commit_succeeded(life_of(tmp_path), execution._Said(ex=ex, request=request_for(), succeeded=Succeeded(message=message)))
    assert found.event is execution._Event.COMMIT_REFUSED
    assert found.said.written == found.said.shown and found.said.shown is not None
    assert ("the commit message was refused" if refusal == "message" else f"git {refusal} of the change was refused: {refusal} said no") in found.said.shown


def test_a_failed_pull_hands_on_its_reason_to_be_written_and_shown(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    make_repo(tmp_path)
    stub_git(monkeypatch, pull_rebase=refused("no route to origin"))
    found = execution._sync(life_of(tmp_path, remote="origin"), execution._Said())
    assert found.event is execution._Event.SYNC_FAILED
    assert found.said.written == found.said.shown == "git pull --rebase from origin failed: no route to origin"


@pytest.mark.parametrize("left", [None, "cannot restore README.md"])
def test_the_note_that_not_all_could_be_undone_is_in_the_record_and_shown_only_when_something_is_left(left: str | None, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch, commit=(refused("hook said no"), git.Committed(sha="abc")))
    if left:
        monkeypatch.setattr(repo, "put_back", lambda root, paths: left)
    out = run_with(tmp_path, changing())
    in_the_record = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["reason"]
    expected = "git commit of the change was refused: hook said no" + (f" (and it could not all be undone: {left})" if left else "")
    assert out.shown_reason == expected == in_the_record
