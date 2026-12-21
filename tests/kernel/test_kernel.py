import json
import pathlib
import re
import subprocess

import pytest

from core import start
from core._execution import Loader, State
from kernel import cli as kernel_main, launch, load

ROOT = pathlib.Path(__file__).resolve().parents[2]
PACKAGE = "fakeops"


def ask(root: pathlib.Path, name: str, text: str = "please", file: str = "a.md") -> None:
    """A request file for the operation `name`, written and committed: a request is pending while git tracks it."""
    (root / PACKAGE / name / "requests").mkdir(parents=True, exist_ok=True)
    (root / PACKAGE / name / "requests" / file).write_text(text)
    for a in (("add", "-A"), ("commit", "-q", "-m", "chore: ask")):
        subprocess.run(["git", *a], cwd=root, check=True, capture_output=True)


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


def test_the_shared_code_of_the_operations_is_no_operation() -> None:
    assert (ROOT / "ops" / "shared" / "__init__.py").exists() and not (ROOT / "ops" / "shared" / "run.py").exists()
    assert "shared" not in load.names(ROOT) and "audit" in load.names(ROOT)
    assert load.find("shared") is None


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


def outcome(name: str = "good", shown: str | None = None, record: str = "fakeops/good/runs/x/record.jsonl") -> start.Outcome:
    return start.Outcome(name=name, request_path=f"{PACKAGE}/{name}/requests/a.md", final_state=State.PUSHED, shown_reason=shown, record_path=record)


def test_a_run_that_succeeded_after_faults_says_how_many_attempts_it_took_and_exits_0(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stand_in_for_core(monkeypatch, (outcome().model_copy(update={"attempts": 3}), outcome()))
    lines = launch.wake(start.Environment(root="x", remote=None))
    assert [l.text for l in lines] == ["good: succeeded after 3 attempts; record: fakeops/good/runs/x/record.jsonl", "good: succeeded; record: fakeops/good/runs/x/record.jsonl"]
    assert launch.say(lines) == 0


def stand_in_for_core(monkeypatch: pytest.MonkeyPatch, outcomes: tuple[start.Outcome, ...]) -> list[tuple[start.Environment, Loader]]:
    given: list[tuple[start.Environment, Loader]] = []
    def run_until_idle(env: start.Environment, load: Loader) -> tuple[start.Outcome, ...]:
        given.append((env, load))
        return outcomes
    monkeypatch.setattr(start, "run_until_idle", run_until_idle)
    return given


# ---- the command-line kernel: it builds the environment, makes the one call, prints, and exits ------------------------------

def test_the_kernel_builds_the_environment_makes_the_one_call_with_the_finder_of_operations_and_prints_each_outcome(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    given = stand_in_for_core(monkeypatch, (outcome("good"), outcome("refuses", "not today", "r")))
    assert kernel_main.main([], fake, PACKAGE) == 1
    [(env, load_)] = given
    assert env == start.Environment(root=str(fake), remote=None, operations=PACKAGE)
    assert load_("good") is load.load("good", PACKAGE) and load_("nothing") is None      # what core is handed finds operations in the package, and says None for none
    assert capsys.readouterr().out == "good: succeeded; record: fakeops/good/runs/x/record.jsonl\nrefuses: stopped: not today; record: r\n"


def test_push_names_the_remote_in_the_environment(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    given = stand_in_for_core(monkeypatch, (outcome(),))
    assert kernel_main.main(["--push", "origin"], fake, PACKAGE) == 0
    assert given[0][0].remote == "origin"


def test_with_nothing_pending_the_kernel_says_so_and_exits_0(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stand_in_for_core(monkeypatch, ())
    assert kernel_main.main([], fake, PACKAGE) == 0
    assert capsys.readouterr().out == "No request is pending; nothing to run.\n"


def test_a_waking_that_stopped_before_it_took_a_request_is_printed_to_stderr_and_exits_1(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stand_in_for_core(monkeypatch, (start.Outcome(name="", request_path="", final_state=State.SYNCING, shown_reason="git pull --rebase from origin failed: no route", record_path=""),))
    assert kernel_main.main([], fake, PACKAGE) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err == "stopped: git pull --rebase from origin failed: no route\n"


def test_a_request_that_made_no_run_is_printed_without_a_record(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stand_in_for_core(monkeypatch, (outcome("nothing", "no such operation", ""),))
    assert kernel_main.main([], fake, PACKAGE) == 1
    assert capsys.readouterr().out == "nothing: stopped: no such operation\n"


def test_what_escapes_core_itself_is_printed_to_stderr_and_exits_1(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def broken(env: start.Environment, load: Loader) -> tuple[start.Outcome, ...]:
        raise OSError("disk full")
    monkeypatch.setattr(start, "run_until_idle", broken)
    assert kernel_main.main([], fake, PACKAGE) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err == "core failed: OSError: disk full\n"


def test_say_appends_each_line_to_the_summary_file_when_there_is_one(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    summary = tmp_path / "summary.md"
    summary.write_text("earlier\n")
    lines = (launch.Line(text="one", succeeded=True, on_stderr=False), launch.Line(text="two", succeeded=False, on_stderr=True))
    assert launch.say(lines, str(summary)) == 1
    assert summary.read_text() == "earlier\none\ntwo\n"
    assert launch.say(lines[:1]) == 0 and capsys.readouterr().out == "one\none\n" and summary.read_text() == "earlier\none\ntwo\n"


# ---- the kernel with the real machine, on a repository ------------------------------------------------------------------------

def test_a_pending_request_is_answered_by_one_commit_that_holds_the_change_the_record_and_the_removal_and_exits_0(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    ask(local, "good", "please")
    assert kernel_main.main([], local, PACKAGE) == 0
    [record] = records(local, "good")
    assert [e["kind"] for e in record] == ["started", "wrote", "changed"] and record[0]["request"] == "please" and record[0]["request_path"] == "fakeops/good/requests/a.md" and record[2]["paths"] == ["done.txt"]
    assert (local / "seen.txt").read_text() == "good|please" and not (local / PACKAGE / "good" / "requests" / "a.md").exists()
    assert subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=local, capture_output=True, text=True).stdout.strip() == "3"      # the start, the request, and the one commit of the run
    files = subprocess.run(["git", "show", "--name-status", "--format=%s", "HEAD"], cwd=local, capture_output=True, text=True).stdout.split()
    assert files[:3] == ["feat(core):", "done", "A"] and "D" in files and "fakeops/good/requests/a.md" in files
    out = capsys.readouterr().out
    assert out.startswith("good: succeeded") and re.search(r"record: fakeops/good/runs/[\w-]+/record\.jsonl", out)


def test_a_refusal_and_a_raise_are_answered_by_the_record_alone_and_exit_1(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    ask(local, "refuses")
    ask(local, "raises")
    assert kernel_main.main([], local, PACKAGE) == 1
    [refused] = records(local, "refuses")
    [raised] = records(local, "raises")
    assert [e["kind"] for e in refused] == ["started", "faulted", "faulted", "failed"] and refused[1]["reason"] == "not today" and refused[3]["reason"] == "3 attempts were made, and the last one met this fault: not today"
    assert "Traceback" in str(raised[1]["reason"])
    out = capsys.readouterr().out
    assert "raises: stopped: ValueError: it broke; record:" in out and "refuses: stopped: 3 attempts were made, and the last one met this fault: not today; record:" in out
    assert not list((local / PACKAGE).glob("*/requests/*.md"))      # both were taken, though both failed


def test_a_request_for_an_operation_that_is_not_there_is_removed_and_exits_1(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    ask(local, "nothing")
    assert kernel_main.main([], local, PACKAGE) == 1
    assert "nothing: stopped: fakeops/nothing/requests/a.md asks for the operation 'nothing', which does not exist" in capsys.readouterr().out
    assert not (local / PACKAGE / "nothing" / "requests" / "a.md").exists() and not (local / PACKAGE / "nothing" / "runs").exists()


def test_with_no_request_pending_the_real_machine_makes_no_commit(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main([], local, PACKAGE) == 0
    assert capsys.readouterr().out == "No request is pending; nothing to run.\n"
    assert subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=local, capture_output=True, text=True).stdout.strip() == "1"


def test_an_operation_whose_own_import_is_broken_stops_the_waking_as_a_core_failure(local: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    ask(local, "brokenimport")
    assert kernel_main.main([], local, PACKAGE) == 1
    assert "core failed: ModuleNotFoundError" in capsys.readouterr().err


def test_a_waking_outside_a_repository_stops_with_a_complaint_and_exits_1(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main([], fake, PACKAGE) == 1
    assert "core failed: RuntimeError: git could not list the files" in capsys.readouterr().err


def test_the_kernel_knows_no_operation_by_name() -> None:
    hits = [str(p.relative_to(ROOT)) for p in sorted((ROOT / "kernel").rglob("*")) if p.is_file() and "__pycache__" not in p.parts and "audit" in p.read_text(errors="ignore").lower()]
    assert hits == []


def test_find_gives_the_operation_or_none(fake: pathlib.Path) -> None:
    assert load.find("good", PACKAGE) is load.load("good", PACKAGE) and load.find("nothing", PACKAGE) is None and load.find("norun", PACKAGE) is None
