import json
import pathlib
import re
from unittest.mock import create_autospec

from collections.abc import Callable

import pytest

from core import commit, execution
from core.execution import AcceptedEntry, CalledEntry, CommittedEntry, RejectedEntry, _FailedEntry, _PublishedEntry, _StartedEntry
from infra import fs, git

import captured


def stub_git(monkeypatch: pytest.MonkeyPatch, **results: object) -> dict[str, object]:
    stubs: dict[str, object] = {}
    for name, default in (("add", git.Done()), ("commit", git.Committed(sha="abc")), ("push", git.Done()), ("pull_rebase", git.Done())):
        r = results.get(name, default)
        stubs[name] = create_autospec(getattr(git, name), side_effect=list(r) if isinstance(r, tuple) else None, return_value=None if isinstance(r, tuple) else r)
        monkeypatch.setattr(git, name, stubs[name])
    return stubs


def started(tmp_path: pathlib.Path, name: str = "op") -> execution.Execution:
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


def test_the_id_is_in_us_eastern_time(tmp_path: pathlib.Path) -> None:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("America/New_York"))
    stamp = started(tmp_path).id[:17]
    assert abs((datetime.strptime(stamp, "%Y-%m-%d-%H%M%S").replace(tzinfo=ZoneInfo("America/New_York")) - now).total_seconds()) < 60


def test_two_starts_in_one_second_get_different_folders(tmp_path: pathlib.Path) -> None:
    ids = {started(tmp_path).folder for _ in range(20)}
    assert len(ids) == 20


def test_what_is_noted_is_read_back_equal_and_in_order(tmp_path: pathlib.Path) -> None:
    started(tmp_path)
    made = (CalledEntry(receipt=captured.answered("x"), attempt=1), RejectedEntry(reason="no"), CalledEntry(receipt=captured.capture("bad-model"), attempt=2),
            CalledEntry(receipt=receipt_invalid(), attempt=1), AcceptedEntry(), CommittedEntry(paths=("a", "b")), _FailedEntry(reason="boom"))
    for e in made:
        execution.note(e)
    assert execution._entries()[1:] == made
    assert [e.kind for e in execution._entries()] == ["started", "called", "rejected", "called", "called", "accepted", "committed", "failed"]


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


def run_with(tmp_path: pathlib.Path, operation: Callable[[execution.Execution], str | None], remote: str | None = None, name: str = "op") -> execution.Outcome:
    return execution.run(operation, name=name, env=execution.Environment(root=str(tmp_path), remote=remote, request="do it"))


def kinds(outcome: execution.Outcome, tmp_path: pathlib.Path) -> list[str]:
    return [json.loads(l)["kind"] for l in (tmp_path / outcome.record_path).read_text().splitlines()]


def refused(why: str) -> git.Failed:
    return git.Failed(code=1, stderr=why)


# ---- the table, one row per test -----------------------------------------------------------------------------------

def test_row_start_makes_the_run_folder_and_writes_the_started_entry(tmp_path: pathlib.Path) -> None:
    seen: list[str] = []
    def op(this: execution.Execution) -> None:
        seen.append(str(execution._state.get()))
        assert [e.kind for e in execution._entries()] == ["started"] and (tmp_path / this.folder / "record.jsonl").exists()
    run_with(tmp_path, op)
    assert seen == ["State.RUNNING"]


def test_row_running_and_nothing_returned_is_succeeded_and_writes_nothing(tmp_path: pathlib.Path) -> None:
    out = run_with(tmp_path, lambda this: None)
    assert out.final_state is execution.State.SUCCEEDED and out.shown_reason is None and kinds(out, tmp_path) == ["started"]
    assert out.record_path.startswith("ops/op/runs/") and out.record_path.endswith("/record.jsonl")


def test_row_running_and_a_reason_returned_is_failed_with_the_reason_in_the_record(tmp_path: pathlib.Path) -> None:
    out = run_with(tmp_path, lambda this: "not today")
    assert out.final_state is execution.State.FAILED and out.shown_reason == "not today"
    last = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])
    assert kinds(out, tmp_path) == ["started", "failed"] and last["reason"] == "not today"


def test_row_running_and_the_operation_raising_is_failed_with_the_traceback_in_the_record_and_the_short_text_shown(tmp_path: pathlib.Path) -> None:
    def op(this: execution.Execution) -> str | None:
        raise ValueError("it broke")
    out = run_with(tmp_path, op)
    reason = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])["reason"]
    assert out.final_state is execution.State.FAILED and out.shown_reason == "ValueError: it broke"
    assert "Traceback" in reason and "ValueError: it broke" in reason


@pytest.mark.parametrize("returns", [None, "no"])
def test_row_succeeded_or_failed_with_a_remote_is_recorded_by_one_commit_of_the_folder(returns: str | None, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    states: list[object] = []
    monkeypatch.setattr(git, "push", lambda *a: (states.append(execution._state.get()), git.Done())[1])
    out = run_with(tmp_path, lambda this: returns, remote="origin", name="audit")
    folder = out.record_path.removesuffix("/record.jsonl")
    stubs["add"].assert_called_once_with(tmp_path, (folder,))      # type: ignore[attr-defined]
    assert stubs["commit"].call_count == 1  # type: ignore[attr-defined]
    (root, message), _ = stubs["commit"].call_args  # type: ignore[attr-defined]
    assert root == tmp_path and not isinstance(commit.parse(message), commit.Rejected) and message.startswith("chore(audit): a run that committed nothing, record only")
    assert states == [execution.State.RECORDED]      # the push comes after the commit of the record


def test_row_recorded_after_a_commit_of_the_operation_uses_the_subject_of_a_run_that_committed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    run_with(tmp_path, lambda this: execution.note(CommittedEntry(paths=("a",))), remote="origin", name="audit")
    (_, message), _ = stubs["commit"].call_args  # type: ignore[attr-defined]
    assert message.startswith("chore(audit): the record of a run that committed its result\n")


def test_row_recorded_and_push_accepted_first_time_is_pushed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    out = run_with(tmp_path, lambda this: None, remote="origin")
    assert out.final_state is execution.State.PUSHED
    stubs["push"].assert_called_once_with(tmp_path, "origin", "HEAD")  # type: ignore[attr-defined]
    stubs["pull_rebase"].assert_not_called()  # type: ignore[attr-defined]


def test_row_recorded_and_push_accepted_after_one_rebase_is_pushed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=(refused("fetch first"), git.Done()))
    out = run_with(tmp_path, lambda this: None, remote="origin")
    assert out.final_state is execution.State.PUSHED
    stubs["pull_rebase"].assert_called_once_with(tmp_path, "origin")  # type: ignore[attr-defined]
    assert stubs["push"].call_count == 2  # type: ignore[attr-defined]


def test_row_recorded_and_push_refused_twice_is_push_refused_without_a_third_try(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=(refused("first"), refused("second")))
    out = run_with(tmp_path, lambda this: None, remote="origin")
    assert out.final_state is execution.State.PUSH_REFUSED and out.shown_reason is None
    assert stubs["push"].call_count == 2 and stubs["pull_rebase"].call_count == 1  # type: ignore[attr-defined]
    assert kinds(out, tmp_path) == ["started"]      # nothing is written after the commit


def test_row_recorded_and_the_rebase_failing_is_push_refused_without_another_push(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=refused("fetch first"), pull_rebase=refused("conflict"))
    out = run_with(tmp_path, lambda this: None, remote="origin")
    assert out.final_state is execution.State.PUSH_REFUSED
    assert stubs["push"].call_count == 1  # type: ignore[attr-defined]


@pytest.mark.parametrize("returns, state", [(None, execution.State.SUCCEEDED), ("no", execution.State.FAILED)])
def test_row_succeeded_or_failed_without_a_remote_stays_and_touches_no_git(returns: str | None, state: execution.State, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    assert run_with(tmp_path, lambda this: returns).final_state is state
    for st in stubs.values():
        st.assert_not_called()  # type: ignore[attr-defined]


def test_every_row_of_the_table_is_covered_by_a_row_test() -> None:
    assert len(execution._TRANSITIONS) == 9


# ---- what is not in the table ---------------------------------------------------------------------------------------

def test_a_pair_that_is_not_in_the_table_raises() -> None:
    with pytest.raises(LookupError, match="PUSHED has no move for the event NO_REMOTE"):
        execution._after(execution.State.PUSHED, execution._Event.NO_REMOTE)
    with pytest.raises(LookupError, match="not begun has no move"):
        execution._after(None, execution._Event.PUSH_ACCEPTED)


@pytest.mark.parametrize("state", [execution.State.SUCCEEDED, execution.State.FAILED, execution.State.RECORDED, execution.State.PUSHED, execution.State.PUSH_REFUSED])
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


def test_an_operation_that_writes_after_it_has_returned_cannot_reach_the_record(tmp_path: pathlib.Path) -> None:
    out = run_with(tmp_path, lambda this: None)
    with pytest.raises(RuntimeError, match="SUCCEEDED"):
        execution.note(AcceptedEntry())
    assert kinds(out, tmp_path) == ["started"]


# ---- the record's own commit failing ----------------------------------------------------------------------------------

@pytest.mark.parametrize("which", ["add", "commit"])
def test_a_git_failure_of_the_record_commit_is_noted_in_the_uncommitted_record_and_the_push_still_follows(which: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, **{which: refused(f"{which} refused")})
    out = run_with(tmp_path, lambda this: None, remote="origin")
    last = json.loads((tmp_path / out.record_path).read_text().splitlines()[-1])
    assert last["kind"] == "failed" and f"{which} refused" in last["reason"]
    stubs["push"].assert_called_once()  # type: ignore[attr-defined]


def test_a_name_that_cannot_be_a_commit_scope_is_noted_and_nothing_is_committed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    out = run_with(tmp_path, lambda this: None, remote="origin", name="Not A Scope")
    assert kinds(out, tmp_path)[-1] == "failed"
    stubs["commit"].assert_not_called()  # type: ignore[attr-defined]


def test_a_record_stored_with_the_old_kind_published_still_reads_and_counts_as_a_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    old = _PublishedEntry(paths=("AUDIT.md",))
    assert execution._ENTRY.validate_json(old.model_dump_json()) == old and '"kind":"published"' in old.model_dump_json()
    def op(this: execution.Execution) -> None:
        path = tmp_path / this.folder / "record.jsonl"
        path.write_text(path.read_text() + old.model_dump_json() + "\n")
    run_with(tmp_path, op, remote="origin", name="audit")
    (_, message), _ = stubs["commit"].call_args  # type: ignore[attr-defined]
    assert message.startswith("chore(audit): the record of a run that committed its result\n")


def test_no_write_to_the_record_follows_its_commit(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    events: list[str] = []
    real_write = fs.write
    monkeypatch.setattr(fs, "write", lambda path, text: (events.append(f"write {path.name}"), real_write(path, text))[1])
    stub_git(monkeypatch)
    monkeypatch.setattr(git, "commit", lambda root, message: (events.append("commit"), git.Committed(sha="abc"))[1])
    run_with(tmp_path, lambda this: "boom", remote="origin")
    assert events.count("commit") == 1 and "write record.jsonl" not in events[events.index("commit"):]


def test_the_folder_of_a_record_comes_from_the_operations_folder_of_the_environment_and_the_name(tmp_path: pathlib.Path) -> None:
    ex = execution._start("mine", execution.Environment(root=str(tmp_path), remote=None, request="", operations="elsewhere"))
    assert ex.folder == f"elsewhere/mine/runs/{ex.id}"
