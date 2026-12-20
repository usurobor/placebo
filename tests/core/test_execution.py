import json
import pathlib
import re
from unittest.mock import create_autospec

import pytest

from core import commit, execution
from core.execution import AcceptedEntry, CalledEntry, FailedEntry, PublishedEntry, RejectedEntry, StartedEntry
from infra import fs, git

import captured


def stub_git(monkeypatch: pytest.MonkeyPatch, **results: object) -> dict[str, object]:
    stubs: dict[str, object] = {}
    for name, default in (("add", git.Done()), ("commit", git.Committed(sha="abc")), ("push", git.Done()), ("pull_rebase", git.Done())):
        r = results.get(name, default)
        stubs[name] = create_autospec(getattr(git, name), side_effect=list(r) if isinstance(r, tuple) else None, return_value=None if isinstance(r, tuple) else r)
        monkeypatch.setattr(git, name, stubs[name])
    return stubs


def started(tmp_path: pathlib.Path, push_to: str | None = None, name: str = "op") -> execution.Execution:
    return execution.start(name, str(tmp_path), "runs", request="do it", push_to=push_to)


def lines(ex: execution.Execution) -> list[dict[str, object]]:
    return [json.loads(l) for l in (pathlib.Path(ex.root) / ex.folder / "record.jsonl").read_text().splitlines()]


def test_start_makes_the_current_execution_and_its_first_entry(tmp_path: pathlib.Path) -> None:
    ex = started(tmp_path)
    assert execution.current() == ex
    assert ex.name == "op" and ex.root == str(tmp_path) and ex.request == "do it" and ex.push_to is None
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{6}-[0-9a-f]{6}", ex.id) and ex.folder == f"runs/{ex.id}"
    first = lines(ex)
    assert len(first) == 1 and first[0]["kind"] == "started" and first[0]["name"] == "op" and first[0]["request"] == "do it" and "at" in first[0]
    assert execution.entries() == (StartedEntry(name="op", request="do it", at=execution.entries()[0].at),)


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
            CalledEntry(receipt=receipt_invalid(), attempt=1), AcceptedEntry(), PublishedEntry(paths=("a", "b")), FailedEntry(reason="boom"))
    for e in made:
        execution.note(e)
    assert execution.entries()[1:] == made
    assert [e.kind for e in execution.entries()] == ["started", "called", "rejected", "called", "called", "accepted", "published", "failed"]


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
    with pytest.raises(LookupError, match="call `start` first"):
        execution.current()


def test_end_with_an_error_and_nothing_published_commits_the_record_only_and_pushes_it(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    ex = started(tmp_path, push_to="origin", name="audit")
    execution.end("boom")
    assert [l["kind"] for l in lines(ex)] == ["started", "failed"] and lines(ex)[-1]["reason"] == "boom"
    stubs["add"].assert_called_once_with(tmp_path, (ex.folder,))      # type: ignore[attr-defined]
    (root, message), _ = stubs["commit"].call_args                    # type: ignore[attr-defined]
    assert root == tmp_path and not isinstance(commit.parse(message), commit.Rejected) and message.startswith("chore(audit): a run that published nothing, record only")
    stubs["push"].assert_called_once_with(tmp_path, "origin", "HEAD")  # type: ignore[attr-defined]
    with pytest.raises(LookupError):
        execution.current()


def test_end_after_a_publish_commits_the_record_with_the_subject_of_a_run_that_published(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    ex = started(tmp_path, push_to="origin", name="audit")
    execution.note(PublishedEntry(paths=("a",)))
    execution.end(None)
    assert [l["kind"] for l in lines(ex)] == ["started", "published"]
    (_, message), _ = stubs["commit"].call_args  # type: ignore[attr-defined]
    assert not isinstance(commit.parse(message), commit.Rejected) and message.startswith("chore(audit): the record of a run that published\n")
    stubs["push"].assert_called_once_with(tmp_path, "origin", "HEAD")  # type: ignore[attr-defined]


def test_end_without_an_error_notes_no_failure(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stub_git(monkeypatch)
    ex = started(tmp_path, push_to="origin")
    execution.end(None)
    assert [l["kind"] for l in lines(ex)] == ["started"]


def test_end_without_push_to_commits_nothing_pushes_nothing_and_touches_no_git(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    ex = started(tmp_path)
    execution.end("boom")
    assert lines(ex)[-1]["kind"] == "failed" and len(lines(ex)) == 2
    for s in stubs.values():
        s.assert_not_called()  # type: ignore[attr-defined]


@pytest.mark.parametrize("which", ["add", "commit"])
def test_end_never_raises_for_a_git_failure_before_the_commit_and_notes_it(which: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, **{which: git.Failed(code=1, stderr=f"{which} refused")})
    ex = started(tmp_path, push_to="origin")
    execution.end(None)
    last = lines(ex)[-1]
    assert last["kind"] == "failed" and f"{which} refused" in str(last["reason"])
    stubs["push"].assert_not_called()  # type: ignore[attr-defined]


def test_end_with_a_name_that_cannot_be_a_commit_scope_notes_it_and_returns(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch)
    ex = started(tmp_path, push_to="origin", name="Not A Scope")
    execution.end(None)
    assert lines(ex)[-1]["kind"] == "failed"
    stubs["commit"].assert_not_called()  # type: ignore[attr-defined]


def refused(why: str) -> git.Failed:
    return git.Failed(code=1, stderr=why)


def test_a_push_refused_once_is_rebased_and_pushed_again(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=(refused("fetch first"), git.Done()))
    started(tmp_path, push_to="origin")
    execution.end(None)
    stubs["pull_rebase"].assert_called_once_with(tmp_path, "origin")  # type: ignore[attr-defined]
    assert stubs["push"].call_count == 2  # type: ignore[attr-defined]


def test_a_push_refused_twice_is_given_up_quietly(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stubs = stub_git(monkeypatch, push=(refused("first"), refused("second")))
    started(tmp_path, push_to="origin")
    execution.end(None)
    assert stubs["push"].call_count == 2 and stubs["pull_rebase"].call_count == 1  # type: ignore[attr-defined]
    assert capsys.readouterr() == ("", "")


def test_a_rebase_that_fails_is_not_followed_by_another_push(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    stubs = stub_git(monkeypatch, push=refused("fetch first"), pull_rebase=refused("conflict"))
    started(tmp_path, push_to="origin")
    execution.end(None)
    assert stubs["push"].call_count == 1  # type: ignore[attr-defined]


# ---- the record is committed once: nothing writes it after its commit ----------------------------------------------

SCENARIOS = {
    "success": dict(published=True, error=None, push=git.Done()),
    "failure before any publish": dict(published=False, error="boom", push=git.Done()),
    "failure reported after a publish": dict(published=True, error="the model's second call failed", push=git.Done()),
    "push refused once, then accepted": dict(published=True, error=None, push=(refused("fetch first"), git.Done())),
    "push refused twice": dict(published=True, error="x", push=(refused("a"), refused("b"))),
}


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_no_write_to_the_record_follows_its_commit(scenario: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    how = SCENARIOS[scenario]
    events: list[str] = []
    committed: list[bytes] = []
    real_write = fs.write
    monkeypatch.setattr(fs, "write", lambda path, text: (events.append(f"write {path.name}"), real_write(path, text))[1])
    stubs = stub_git(monkeypatch, push=how["push"])

    def committing(root: pathlib.Path, message: str) -> git.Committed:
        events.append("commit")
        committed.append((tmp_path / ex.folder / "record.jsonl").read_bytes())
        return git.Committed(sha="abc")
    monkeypatch.setattr(git, "commit", committing)
    ex = started(tmp_path, push_to="origin")
    if how["published"]:
        execution.note(PublishedEntry(paths=("a",)))
    execution.end(how["error"])  # type: ignore[arg-type]
    assert events.count("commit") == 1
    assert "write record.jsonl" not in events[events.index("commit"):]
    assert (tmp_path / ex.folder / "record.jsonl").read_bytes() == committed[0]      # the file on disk is the file that was committed
    assert stubs["push"].call_count == (2 if "twice" in scenario or "once" in scenario else 1)  # type: ignore[attr-defined]
