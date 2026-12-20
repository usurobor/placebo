import pathlib

import pytest

from core import start
from core._execution import Loader, State
from kernel import github

PACKAGE = "fakeops"


def outcome(name: str = "good", shown: str | None = None) -> start.Outcome:
    return start.Outcome(name=name, request_path=f"{PACKAGE}/{name}/requests/a.md", final_state=State.PUSHED, shown_reason=shown, record_path=f"{PACKAGE}/{name}/runs/x/record.jsonl")


def stand_in_for_core(monkeypatch: pytest.MonkeyPatch, outcomes: tuple[start.Outcome, ...]) -> list[tuple[start.Environment, Loader]]:
    given: list[tuple[start.Environment, Loader]] = []
    def run_until_idle(env: start.Environment, load: Loader) -> tuple[start.Outcome, ...]:
        given.append((env, load))
        return outcomes
    monkeypatch.setattr(start, "run_until_idle", run_until_idle)
    return given


def test_main_builds_the_environment_with_the_remote_origin_makes_the_one_call_and_prints(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    given = stand_in_for_core(monkeypatch, (outcome(),))
    assert github.main({}, tmp_path, PACKAGE) == 0
    assert [env for env, _ in given] == [start.Environment(root=str(tmp_path), remote="origin", operations=PACKAGE)]
    assert capsys.readouterr().out == f"good: succeeded; record: {PACKAGE}/good/runs/x/record.jsonl\n"


def test_main_writes_each_line_to_the_summary_file_when_there_is_one_and_exits_1_if_any_run_did_not_succeed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stand_in_for_core(monkeypatch, (outcome("good"), outcome("refuses", "not today")))
    summary = tmp_path / "summary.md"
    summary.write_text("earlier\n")
    assert github.main({"GITHUB_STEP_SUMMARY": str(summary)}, tmp_path, PACKAGE) == 1
    lines = [f"good: succeeded; record: {PACKAGE}/good/runs/x/record.jsonl", f"refuses: stopped: not today; record: {PACKAGE}/refuses/runs/x/record.jsonl"]
    assert capsys.readouterr().out.splitlines() == lines
    assert summary.read_text().splitlines() == ["earlier", *lines]


def test_main_without_a_summary_variable_writes_no_file_and_a_core_failure_goes_to_stderr_and_the_summary(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def broken(env: start.Environment, load: Loader) -> tuple[start.Outcome, ...]:
        raise OSError("disk full")
    monkeypatch.setattr(start, "run_until_idle", broken)
    summary = tmp_path / "summary.md"
    assert github.main({}, tmp_path, PACKAGE) == 1
    assert not summary.exists() and capsys.readouterr().err == "core failed: OSError: disk full\n"
    assert github.main({"GITHUB_STEP_SUMMARY": str(summary)}, tmp_path, PACKAGE) == 1
    assert summary.read_text() == "core failed: OSError: disk full\n"


def test_main_with_nothing_pending_says_so_and_exits_0(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stand_in_for_core(monkeypatch, ())
    assert github.main({}, tmp_path, PACKAGE) == 0
    assert capsys.readouterr().out == "No request is pending; nothing to run.\n"
