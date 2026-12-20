import json
import pathlib
import re
import sys
from collections.abc import Iterator

import pytest

from core import execution
from kernel import cli as kernel_main, load

ROOT = pathlib.Path(__file__).resolve().parents[2]
PACKAGE = "fakeops"


@pytest.fixture
def fake(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[pathlib.Path]:
    """A temporary `fakeops` package of operations, importable for the length of the test."""
    ops = tmp_path / PACKAGE
    files = {
        "__init__.py": "",
        "good/__init__.py": "", "good/run.py": "def run(this):\n    open('seen.txt', 'w').write(this.name + '|' + this.request)\n    return None\n",
        "refuses/__init__.py": "", "refuses/run.py": "def run(this):\n    return 'not today'\n",
        "raises/__init__.py": "", "raises/run.py": "def run(this):\n    raise ValueError('it broke')\n",
        "norun/__init__.py": "", "norun/run.py": "x = 1\n",
        "brokenimport/__init__.py": "", "brokenimport/run.py": "import not_a_module_anywhere\n",
        "Capital/__init__.py": "", "Capital/run.py": "def run(this):\n    return None\n",
        "norunfile/__init__.py": "", "norunfile/other.py": "",
    }
    for name, text in files.items():
        (ops / name).parent.mkdir(parents=True, exist_ok=True)
        (ops / name).write_text(text)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.chdir(tmp_path)
    yield tmp_path
    for m in [m for m in sys.modules if m == PACKAGE or m.startswith(PACKAGE + ".")]:
        del sys.modules[m]
    execution._current.set(None)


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


def test_run_success_ends_the_record_and_exits_0(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main(["run", "good", "--request", "please"], fake, PACKAGE) == 0
    [record] = records(fake, "good")
    assert [e["kind"] for e in record] == ["started"] and record[0]["request"] == "please"
    assert (fake / "seen.txt").read_text() == "good|please"
    out = capsys.readouterr().out
    assert out.startswith("good: succeeded") and re.search(r"record: fakeops/good/runs/[\w-]+/record\.jsonl", out)


def test_run_refusal_notes_the_reason_and_exits_1(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main(["run", "refuses"], fake, PACKAGE) == 1
    [record] = records(fake, "refuses")
    assert [e["kind"] for e in record] == ["started", "failed"] and record[1]["reason"] == "not today"
    assert "not today" in capsys.readouterr().out


def test_run_exception_notes_the_traceback_once_and_exits_1(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main(["run", "raises"], fake, PACKAGE) == 1
    [record] = records(fake, "raises")
    assert [e["kind"] for e in record] == ["started", "failed"]
    assert "Traceback" in str(record[1]["reason"]) and "ValueError: it broke" in str(record[1]["reason"])
    assert "raises: stopped: ValueError: it broke; record:" in capsys.readouterr().out


def test_run_of_an_unknown_name_exits_1_and_starts_nothing(fake: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert kernel_main.main(["run", "nothing"], fake, PACKAGE) == 1
    assert "'nothing'" in capsys.readouterr().err and not (fake / PACKAGE / "nothing").exists()


def test_run_without_push_pushes_nothing_and_touches_no_git(fake: pathlib.Path) -> None:
    assert kernel_main.main(["run", "refuses"], fake, PACKAGE) == 1
    assert not (fake / ".git").exists()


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
    monkeypatch.setattr(execution, "run", lambda operation, **kw: (given.append(kw), execution.Outcome(final_state=execution.State.SUCCEEDED, shown_reason=None, record_path="r"))[1])
    kernel_main.main(["run", "good"], fake, PACKAGE)
    assert given[0]["env"].remote is None and given[0]["env"].request == ""


def test_what_escapes_core_itself_is_printed_to_stderr_and_exits_1(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def broken(operation: object, **kw: object) -> execution.Outcome:
        raise OSError("disk full")
    monkeypatch.setattr(execution, "run", broken)
    assert kernel_main.main(["run", "good"], fake, PACKAGE) == 1
    captured = capsys.readouterr()
    assert captured.out == "" and "good: core failed: OSError: disk full" in captured.err
