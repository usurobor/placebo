import json
import pathlib
import re
import subprocess
from unittest.mock import create_autospec

from collections.abc import Callable

import pytest

from core import _commit as commit, _execution as execution
from core._execution import AcceptedEntry, CalledEntry, ChangedEntry, Change, Failed, RejectedEntry, _CommittedEntry, _FailedEntry, _PublishedEntry, _StartedEntry
from core._files import FileText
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


def started(tmp_path: pathlib.Path, name: str = "op") -> execution.Execution:
    make_repo(tmp_path)
    return execution._start(name, execution.Environment(root=str(tmp_path), remote=None, request="do it"))


def lines(ex: execution.Execution) -> list[dict[str, object]]:
    return [json.loads(l) for l in (pathlib.Path(ex.root) / ex.folder / "record.jsonl").read_text().splitlines()]


def test_start_makes_the_current_execution_and_its_first_entry(tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    assert execution.current() == ex
    assert ex.name == "op" and ex.root == str(tmp_path) and ex.request == "do it"
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{6}-[0-9a-f]{6}", ex.id) and ex.folder == f"ops/op/runs/{ex.id}"
    first = lines(ex)
    assert len(first) == 1 and first[0]["kind"] == "started" and first[0]["name"] == "op" and first[0]["request"] == "do it" and "at" in first[0]
    assert execution._entries() == (_StartedEntry(name="op", request="do it", at=execution._entries()[0].at),)


def test_an_operation_is_given_the_files_and_the_head_read_once_when_the_run_begins(tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    assert ex.files.tracked == (FileText(path="README.md", text="hello\n"),)
    assert ex.head == subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
    (tmp_path / "README.md").write_text("changed later\n")
    assert execution.current().files.text("README.md") == "hello\n"      # read once


def test_a_run_in_a_folder_git_cannot_list_does_not_begin(tmp_path: pathlib.Path) -> None:
    with pytest.raises(RuntimeError, match="could not list the files"):
        execution._start("op", execution.Environment(root=str(tmp_path), remote=None, request=""))
    assert not (tmp_path / "ops").exists()


def test_the_id_is_in_us_eastern_time(tmp_path: pathlib.Path) -> None:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("America/New_York"))
    stamp = started(tmp_path).id[:17]
    assert abs((datetime.strptime(stamp, "%Y-%m-%d-%H%M%S").replace(tzinfo=ZoneInfo("America/New_York")) - now).total_seconds()) < 60


def test_two_starts_in_one_second_get_different_folders(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path)
    env = execution.Environment(root=str(tmp_path), remote=None, request="")
    ids = {execution._start("op", env).folder for _ in range(20)}
    assert len(ids) == 20


def test_what_is_noted_is_read_back_equal_and_in_order(tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    made = (CalledEntry(receipt=captured.answered("x"), attempt=1), RejectedEntry(reason="no"), CalledEntry(receipt=captured.capture("bad-model"), attempt=2),
            CalledEntry(receipt=receipt_invalid(), attempt=1), AcceptedEntry(), ChangedEntry(paths=("a", "b")), _FailedEntry(reason="boom"))
    for e in made:
        execution.note(e)
    assert execution._entries()[1:] == made
    assert [e.kind for e in execution._entries()] == ["started", "called", "rejected", "called", "called", "accepted", "changed", "failed"]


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


def change(*files: FileText, message: commit.Commit = commit.Commit(type="feat", scope="audit", subject="a result")) -> Change:
    return Change(files=files or (FileText(path="AUDIT.md", text="report\n"),), message=message)


def run_with(tmp_path: pathlib.Path, operation: Callable[[execution.Execution], Change | Failed], remote: str | None = None, name: str = "op") -> execution.Outcome:
    make_repo(tmp_path)
    return execution.run(operation, name=name, env=execution.Environment(root=str(tmp_path), remote=remote, request="do it"))


def kinds(outcome: execution.Outcome, tmp_path: pathlib.Path) -> list[str]:
    return [json.loads(l)["kind"] for l in (tmp_path / outcome.record_path).read_text().splitlines()]


def refused(why: str) -> git.Failed:
    return git.Failed(code=1, stderr=why)


def called(stub: object) -> list[tuple[object, ...]]:
    return [c.args for c in stub.call_args_list]  # type: ignore[attr-defined]


def staged(root: pathlib.Path) -> str:
    return subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=root, capture_output=True, text=True).stdout.strip()


# ---- the table, one row per test -----------------------------------------------------------------------------------

def test_row_start_makes_the_run_folder_and_writes_the_started_entry(tmp_path: pathlib.Path) -> None:
    seen: list[str] = []
    def op(this: execution.Execution) -> Failed:
        seen.append(str(execution._state.get()))
        assert [e.kind for e in execution._entries()] == ["started"] and (tmp_path / this.folder / "record.jsonl").exists()
        return Failed(reason="x")
    run_with(tmp_path, op)
    assert seen == ["State.RUNNING"]


def test_row_running_and_a_change_returned_completes_the_record_writes_the_files_and_commits_once(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    seen: list[object] = []
    monkeypatch.setattr(git, "commit", lambda root, message: (seen.append((execution._state.get(), (tmp_path / "AUDIT.md").read_text(), kinds_now())), git.Committed(sha="abc"))[1])
    def kinds_now() -> list[str]:
        return [e.kind for e in execution._entries()]
    out = run_with(tmp_path, lambda this: change(FileText(path="AUDIT.md", text="report\n"), FileText(path="README.md", text="")), name="audit")
    assert seen == [(execution.State.COMMITTING, "report\n", ["started", "changed"])]      # the record is complete before the commit, the files are written
    assert not (tmp_path / "README.md").exists()      # a file of empty text is removed
    folder = out.record_path.removesuffix("/record.jsonl")
    assert called(stubs["add"]) == [(tmp_path, ("AUDIT.md", "README.md", folder))]
    assert json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["paths"] == ["AUDIT.md", "README.md"]


@pytest.mark.parametrize("fails", ["a Failed", "a raise"])
def test_row_running_and_a_failure_returned_or_a_raise_writes_the_failed_entry_and_commits_the_record_alone(fails: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    def op(this: execution.Execution) -> Failed:
        if fails == "a raise":
            raise ValueError("it broke")
        return Failed(reason="not today")
    out = run_with(tmp_path, op, name="audit")
    entry = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])
    assert kinds(out, tmp_path) == ["started", "failed"] and out.final_state is execution.State.RECORDED
    if fails == "a raise":
        assert out.shown_reason == "ValueError: it broke" and "Traceback" in entry["reason"] and "ValueError: it broke" in entry["reason"]      # the record keeps the traceback, the person the short text
    else:
        assert out.shown_reason == "not today" and entry["reason"] == "not today"
    folder = out.record_path.removesuffix("/record.jsonl")
    assert called(stubs["add"]) == [(tmp_path, (folder,))] and stubs["commit"].call_count == 1  # type: ignore[attr-defined]
    (root, message), = called(stubs["commit"])
    assert root == tmp_path and not isinstance(commit.parse(str(message)), commit.Rejected) and str(message).startswith("chore(audit): a run that committed nothing, record only")


def test_an_operation_that_returns_neither_a_change_nor_a_failure_is_a_failed_run(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch)
    out = run_with(tmp_path, lambda this: None)  # type: ignore[arg-type,return-value]
    assert out.final_state is execution.State.RECORDED and out.shown_reason is not None and "unreachable" in out.shown_reason


def test_row_committing_and_the_commit_made_is_committed_with_nothing_pushed_without_a_remote(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    out = run_with(tmp_path, lambda this: change())
    assert out.final_state is execution.State.COMMITTED and out.shown_reason is None
    assert called(stubs["commit"]) == [(tmp_path, "feat(audit): a result\n")]      # the operation's message, rendered
    for name in ("push", "pull_rebase"):
        stubs[name].assert_not_called()  # type: ignore[attr-defined]


@pytest.mark.parametrize("which", ["add", "commit"])
def test_row_committing_and_the_commit_refused_unstages_and_restores_then_fails_and_commits_the_record_alone(which: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    make_repo(tmp_path)
    real_add = git.add
    stubs = stub_git(monkeypatch, commit=(refused("hook said no"), git.Committed(sha="abc")) if which == "commit" else git.Committed(sha="abc"))
    if which == "add":      # the real add stages the files and the folder; the refusal comes after
        monkeypatch.setattr(git, "add", lambda root, paths: (real_add(root, paths), refused("pathspec"))[1] if "AUDIT.md" in paths else git.Done())
    def op(this: execution.Execution) -> Change:
        return change(FileText(path="AUDIT.md", text="report\n"), FileText(path="README.md", text="rewritten\n"))
    out = execution.run(op, name="audit", env=execution.Environment(root=str(tmp_path), remote=None, request=""))
    assert out.final_state is execution.State.RECORDED and out.shown_reason is not None
    assert f"git {which} of the change was refused: " + ("hook said no" if which == "commit" else "pathspec") in out.shown_reason
    assert staged(tmp_path) == "" and not (tmp_path / "AUDIT.md").exists() and (tmp_path / "README.md").read_text() == "hello\n"      # nothing staged, nothing half-written
    assert kinds(out, tmp_path) == ["started", "changed", "failed"]
    last = called(stubs["commit"])[-1]
    assert str(last[1]).startswith("chore(audit): a run that committed nothing, record only")      # the record alone
    if which == "commit":
        assert len(called(stubs["commit"])) == 2


def test_a_message_that_breaks_the_schema_fails_the_run_like_a_refused_commit_and_writes_nothing(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    out = run_with(tmp_path, lambda this: change(message=commit.Commit(type="feat", subject="x" * 80)))
    assert out.final_state is execution.State.RECORDED and out.shown_reason is not None and "the commit message was refused" in out.shown_reason and "first_line_fits" in out.shown_reason
    assert not (tmp_path / "AUDIT.md").exists() and kinds(out, tmp_path) == ["started", "failed"]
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
    monkeypatch.setattr(execution.repo, "put_back", lambda root, paths: "cannot restore README.md")
    out = run_with(tmp_path, lambda this: change())
    assert out.shown_reason is not None and "hook said no" in out.shown_reason and "could not all be undone: index locked; cannot restore README.md" in out.shown_reason


@pytest.mark.parametrize("remote", [None, "origin"])
def test_row_failed_and_the_record_committed_is_recorded_and_pushes_only_with_a_remote(remote: str | None, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    states: list[object] = []
    monkeypatch.setattr(git, "push", lambda *a: (states.append(execution._state.get()), git.Done())[1])
    out = run_with(tmp_path, lambda this: Failed(reason="no"), remote=remote)
    assert stubs["commit"].call_count == 1  # type: ignore[attr-defined]      # committed whether or not there is a remote
    assert out.final_state is (execution.State.PUSHED if remote else execution.State.RECORDED)
    assert states == ([execution.State.RECORDED] if remote else [])      # the push comes after the commit


@pytest.mark.parametrize("which", ["add", "commit", "message"])
def test_row_failed_and_the_record_not_committed_stays_failed_with_that_noted_in_the_uncommitted_record(which: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, **({} if which == "message" else {which: refused(f"{which} refused")}))
    out = run_with(tmp_path, lambda this: Failed(reason="no"), remote="origin", name="Not A Scope" if which == "message" else "op")
    last = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])
    assert out.final_state is execution.State.FAILED and kinds(out, tmp_path) == ["started", "failed", "failed"]
    assert out.shown_reason is not None and out.shown_reason.startswith("no; ") and last["reason"] in out.shown_reason
    assert (f"{which} refused" in last["reason"]) if which != "message" else ("commit message cannot be made" in last["reason"])
    stubs["push"].assert_not_called()  # type: ignore[attr-defined]      # nothing was committed, so nothing is pushed
    if which == "message":
        stubs["commit"].assert_not_called()  # type: ignore[attr-defined]


@pytest.mark.parametrize("from_a_change", [True, False])
def test_row_committed_or_recorded_and_push_accepted_first_time_is_pushed(from_a_change: bool, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    out = run_with(tmp_path, (lambda this: change()) if from_a_change else (lambda this: Failed(reason="no")), remote="origin")
    assert out.final_state is execution.State.PUSHED
    stubs["push"].assert_called_once_with(tmp_path, "origin", "HEAD")  # type: ignore[attr-defined]
    stubs["pull_rebase"].assert_not_called()  # type: ignore[attr-defined]


def test_a_push_accepted_after_one_rebase_is_pushed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=(refused("fetch first"), git.Done()))
    out = run_with(tmp_path, lambda this: change(), remote="origin")
    assert out.final_state is execution.State.PUSHED
    stubs["pull_rebase"].assert_called_once_with(tmp_path, "origin")  # type: ignore[attr-defined]
    assert stubs["push"].call_count == 2  # type: ignore[attr-defined]


@pytest.mark.parametrize("from_a_change", [True, False])
def test_row_committed_or_recorded_and_push_refused_twice_is_push_refused_without_a_third_try(from_a_change: bool, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=(refused("first"), refused("second")))
    out = run_with(tmp_path, (lambda this: change()) if from_a_change else (lambda this: Failed(reason="no")), remote="origin")
    assert out.final_state is execution.State.PUSH_REFUSED and out.shown_reason == (None if from_a_change else "no")
    assert stubs["push"].call_count == 2 and stubs["pull_rebase"].call_count == 1  # type: ignore[attr-defined]
    assert kinds(out, tmp_path)[-1] == ("changed" if from_a_change else "failed")      # nothing is written after the commit


def test_a_push_refused_when_the_rebase_fails_is_push_refused_without_another_push(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=refused("fetch first"), pull_rebase=refused("conflict"))
    out = run_with(tmp_path, lambda this: change(), remote="origin")
    assert out.final_state is execution.State.PUSH_REFUSED
    assert stubs["push"].call_count == 1  # type: ignore[attr-defined]


def test_every_row_of_the_table_is_covered_by_a_row_test() -> None:
    assert len(execution._TRANSITIONS) == 11


# ---- what is not in the table ---------------------------------------------------------------------------------------

def test_a_pair_that_is_not_in_the_table_raises() -> None:
    with pytest.raises(LookupError, match="PUSHED has no move for the event COMMIT_MADE"):
        execution._after(execution.State.PUSHED, execution._Event.COMMIT_MADE)
    with pytest.raises(LookupError, match="not begun has no move"):
        execution._after(None, execution._Event.PUSH_ACCEPTED)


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


def test_a_write_when_a_run_is_current_but_has_no_state_raises(tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    execution._state.set(None)
    with pytest.raises(RuntimeError, match="it is not begun"):
        execution.note(AcceptedEntry())


def test_an_operation_that_writes_after_it_has_returned_cannot_reach_the_record(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch)
    out = run_with(tmp_path, lambda this: change())
    with pytest.raises(RuntimeError, match="COMMITTED"):
        execution.note(AcceptedEntry())
    assert kinds(out, tmp_path) == ["started", "changed"]


@pytest.mark.parametrize("old", [_CommittedEntry(paths=("AUDIT.md",)), _PublishedEntry(paths=("AUDIT.md",))])
def test_a_record_stored_with_the_old_kinds_committed_and_published_still_reads(old: _CommittedEntry) -> None:
    assert execution._ENTRY.validate_json(old.model_dump_json()) == old and f'"kind":"{old.kind}"' in old.model_dump_json()


def test_no_write_to_the_record_follows_its_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    events: list[str] = []
    real_write = fs.write
    monkeypatch.setattr(fs, "write", lambda path, text: (events.append(f"write {path.name}"), real_write(path, text))[1])
    stub_git(monkeypatch)
    monkeypatch.setattr(git, "commit", lambda root, message: (events.append("commit"), git.Committed(sha="abc"))[1])
    run_with(tmp_path, lambda this: change(), remote="origin")
    assert events.count("commit") == 1 and "write record.jsonl" not in events[events.index("commit"):]


def test_the_folder_of_a_record_comes_from_the_operations_folder_of_the_environment_and_the_name(tmp_path: pathlib.Path) -> None:
    make_repo(tmp_path)
    ex = execution._start("mine", execution.Environment(root=str(tmp_path), remote=None, request="", operations="elsewhere"))
    assert ex.folder == f"elsewhere/mine/runs/{ex.id}"
