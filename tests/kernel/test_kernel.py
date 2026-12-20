import json
import pathlib
import re
import subprocess

import pytest

from core import execution
from kernel import cli as kernel_main, load

ROOT = pathlib.Path(__file__).resolve().parents[2]
PACKAGE = "fakeops"


@pytest.fixture
def local(fake: pathlib.Path) -> pathlib.Path:
    """The `fake` package as a git repository with one commit and no remote."""
    for a in (("init", "-q", "-b", "main"), ("config", "user.name", "t"), ("config", "user.email", "t@t"), ("config", "commit.gpgsign", "false"), ("add", "-A"), ("commit", "-q", "-m", "chore: start")):
        subprocess.run(["git", *a], cwd=fake, check=True, capture_output=True)
    return fake


def records(root: pathlib.Path, name: str) -> list[list[dict[str, object]]]:
    return [[json.loads(l) for l in p.read_text().splitlines()] for p in sorted((root / PACKAGE / name / "runs").glob("*/record.jsonl"))]


def test_names_are_the_folders_with_a_run_py(fake: pathlib.Path) -> None:
    assert load.names(fake, PACKAGE) == ("brokenimport", "good", "norun", "raises", "refuses")
    assert load.names(fake / "nowhere") == ()


def test_load_gives_the_run_of_the_operation(fake: pathlib.Path) -> None:
    run = load.load("good", PACKAGE)
    assert callable(run)


def test_load_of_an_unknown_name_says_the_name(fake: pathlib.Path) -> None:
    with pytest.raises(LookupError, match="'nothing'"):
        load.load("nothing", PACKAGE)
    with pytest.raises(LookupError, match="'norunfile'"):
        load.load("norunfile", PACKAGE)
    with pytest.raises(LookupError, match="'../x'"):
        load.load("../x", PACKAGE)


def test_load_of_a_module_without_run_says_so(fake: pathlib.Path) -> None:
    with pytest.raises(LookupError, match="'norun' has no `run`"):
        load.load("norun", PACKAGE)


def test_load_of_an_operation_whose_own_import_is_missing_is_not_called_unknown(fake: pathlib.Path) -> None:
    with pytest.raises(ModuleNotFoundError, match="not_a_module_anywhere"):
        load.load("brokenimport", PACKAGE)


def test_list_prints_the_operations(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main(["list"], fake, PACKAGE) == 0
    assert capsys.readouterr().out.split() == ["brokenimport", "good", "norun", "raises", "refuses"]


def test_run_success_commits_the_change_and_the_record_in_one_commit_and_exits_0(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    fake = local
    assert kernel_main.main(["run", "good", "--request", "please"], fake, PACKAGE) == 0
    [record] = records(fake, "good")
    assert [e["kind"] for e in record] == ["started", "changed"] and record[0]["request"] == "please" and record[1]["paths"] == ["done.txt"]
    assert (fake / "seen.txt").read_text() == "good|please"
    assert subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=fake, capture_output=True, text=True).stdout.strip() == "2"      # the start, and the one commit of the run
    files = subprocess.run(["git", "show", "--name-only", "--format=%s", "HEAD"], cwd=fake, capture_output=True, text=True).stdout.split()
    assert files[:3] == ["feat(core):", "done", "done.txt"] and files[3].startswith(f"{PACKAGE}/good/runs/")
    out = capsys.readouterr().out
    assert out.startswith("good: succeeded") and re.search(r"record: fakeops/good/runs/[\w-]+/record\.jsonl", out)


def test_run_refusal_notes_the_reason_and_exits_1(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    fake = local
    assert kernel_main.main(["run", "refuses"], fake, PACKAGE) == 1
    [record] = records(fake, "refuses")
    assert [e["kind"] for e in record] == ["started", "failed"] and record[1]["reason"] == "not today"
    assert "not today" in capsys.readouterr().out


def test_run_exception_notes_the_traceback_once_and_exits_1(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    fake = local
    assert kernel_main.main(["run", "raises"], fake, PACKAGE) == 1
    [record] = records(fake, "raises")
    assert [e["kind"] for e in record] == ["started", "failed"]
    assert "Traceback" in str(record[1]["reason"]) and "ValueError: it broke" in str(record[1]["reason"])
    assert "raises: stopped: ValueError: it broke; record:" in capsys.readouterr().out


def test_run_of_an_unknown_name_exits_1_and_starts_nothing(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main(["run", "nothing"], fake, PACKAGE) == 1
    assert "'nothing'" in capsys.readouterr().err and not (fake / PACKAGE / "nothing").exists()


def test_run_without_push_commits_locally_and_names_no_remote(local: pathlib.Path) -> None:
    assert kernel_main.main(["run", "refuses"], local, PACKAGE) == 1
    assert subprocess.run(["git", "remote"], cwd=local, capture_output=True, text=True).stdout == ""
    assert subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=local, capture_output=True, text=True).stdout.strip() == "2"      # the record, alone


def test_run_outside_a_repository_stops_with_a_complaint_and_exits_1(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main(["run", "good"], fake, PACKAGE) == 1
    assert "good: core failed: RuntimeError: git could not list the files" in capsys.readouterr().err


def test_the_kernel_knows_no_operation_by_name() -> None:
    hits = [str(p.relative_to(ROOT)) for p in sorted((ROOT / "kernel").rglob("*")) if p.is_file() and "__pycache__" not in p.parts and "audit" in p.read_text(errors="ignore").lower()]
    assert hits == []


def test_the_kernel_hands_the_loaded_operation_and_the_arguments_to_core_and_exits_by_the_outcome(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    given: list[tuple[object, dict[str, object]]] = []
    def stand_in(operation: object, **kw: object) -> execution.Outcome:
        given.append((operation, kw))
        return execution.Outcome(final_state=execution.State.PUSHED, shown_reason=None, record_path="fakeops/good/runs/x/record.jsonl")
    monkeypatch.setattr(execution, "run", stand_in)
    assert kernel_main.main(["run", "good", "--push", "origin", "--request", "please"], fake, PACKAGE) == 0
    [(operation, kw)] = given
    assert operation is load.load("good", PACKAGE)
    assert kw == dict(name="good", env=execution.Environment(root=str(fake), remote="origin", request="please", operations=PACKAGE))
    assert capsys.readouterr().out == "good: succeeded; record: fakeops/good/runs/x/record.jsonl\n"


def test_a_stopped_outcome_is_printed_with_its_reason_and_exits_1(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(execution, "run", lambda operation, **kw: execution.Outcome(final_state=execution.State.FAILED, shown_reason="not today", record_path="r"))
    assert kernel_main.main(["run", "refuses"], fake, PACKAGE) == 1
    assert capsys.readouterr().out == "refuses: stopped: not today; record: r\n"


def test_a_run_without_a_remote_gives_core_none(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    given: list[dict[str, execution.Environment]] = []
    monkeypatch.setattr(execution, "run", lambda operation, **kw: (given.append(kw), execution.Outcome(final_state=execution.State.COMMITTED, shown_reason=None, record_path="r"))[1])
    kernel_main.main(["run", "good"], fake, PACKAGE)
    assert given[0]["env"].remote is None and given[0]["env"].request == ""


def test_what_escapes_core_itself_is_printed_to_stderr_and_exits_1(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def broken(operation: object, **kw: object) -> execution.Outcome:
        raise OSError("disk full")
    monkeypatch.setattr(execution, "run", broken)
    assert kernel_main.main(["run", "good"], fake, PACKAGE) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and "good: core failed: OSError: disk full" in captured.err
