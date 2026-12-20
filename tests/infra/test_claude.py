import json
import os
import pathlib
import stat
import time
from datetime import timezone

import pytest

from infra.claude import Answered, Reading, InvalidResponse, ProcessFailure, ReportedError, Request, TimedOut, read, run

CAPTURES = pathlib.Path(__file__).resolve().parents[1] / "captures"
HAIKU = ("claude-haiku-5-5",)


def capture(name: str) -> tuple[int, str, str]:
    return int((CAPTURES / f"{name}.exit").read_text()), (CAPTURES / f"{name}.stdout").read_text(), (CAPTURES / f"{name}.stderr").read_text()


def reading(name: str) -> Reading:
    return read(*capture(name))


# ---- read: the nine captures ----------------------------------------------------------------------------

def test_read_answered() -> None:
    r = reading("answered")
    assert r.outcome == Answered(text="ok")
    assert (r.cost_usd, r.turns, r.models) == (0.0006106900000000001, 1, HAIKU)


def test_read_answered_with_a_system_text() -> None:
    r = reading("answered-system")
    assert r.outcome == Answered(text="ok")
    assert (r.cost_usd, r.turns, r.models) == (4.89e-05, 1, HAIKU)


def test_read_bad_model_is_a_reported_error_with_zero_cost_reported() -> None:
    r = reading("bad-model")
    assert isinstance(r.outcome, ReportedError) and "no-such-model-xyz" in r.outcome.message and r.outcome.kind == "success"
    assert (r.cost_usd, r.turns, r.models) == (0.0, 1, ())


def test_read_max_turns_is_a_reported_error_that_still_has_a_cost() -> None:
    r = reading("max-turns")
    assert r.outcome == ReportedError(message="", kind="error_max_turns")
    assert (r.cost_usd, r.turns, r.models) == (0.00072613, 2, HAIKU)


def test_read_no_token_and_bad_token_are_reported_errors() -> None:
    no, bad = reading("no-token"), reading("bad-token")
    assert isinstance(no.outcome, ReportedError) and "Not logged in" in no.outcome.message
    assert isinstance(bad.outcome, ReportedError) and "401" in bad.outcome.message
    assert no.models == bad.models == ()


def test_read_bad_flag_and_empty_prompt_are_process_failures_carrying_stderr() -> None:
    for name, word in (("bad-flag", "--no-such-flag"), ("empty-prompt", "Input must be provided")):
        r = reading(name)
        assert isinstance(r.outcome, ProcessFailure) and word in r.outcome.detail and "1" in r.outcome.detail, name
        assert (r.cost_usd, r.turns, r.models) == (None, None, ())


def test_read_the_timeout_capture_is_a_process_failure_not_a_timeout() -> None:
    """Exit 124 came from the `timeout` utility, not from our deadline: read only sees an exit code and no output."""
    r = reading("timeout")
    assert isinstance(r.outcome, ProcessFailure) and "124" in r.outcome.detail


# ---- read: counterexamples -------------------------------------------------------------------------------

def test_read_exit_0_with_an_empty_object_is_an_invalid_response() -> None:
    assert isinstance(read(0, "{}", "").outcome, InvalidResponse)


def test_read_exit_0_with_nothing_or_text_is_an_invalid_response() -> None:
    assert isinstance(read(0, "", "").outcome, InvalidResponse)
    assert isinstance(read(0, "hello", "").outcome, InvalidResponse)
    assert isinstance(read(0, "[1, 2]", "").outcome, InvalidResponse)


def test_read_exit_0_with_a_result_that_is_a_number_is_an_invalid_response_and_keeps_the_cost() -> None:
    r = read(0, json.dumps({"result": 5, "total_cost_usd": 0.5, "num_turns": 3}), "")
    assert isinstance(r.outcome, InvalidResponse)
    assert (r.cost_usd, r.turns) == (0.5, 3)


def test_read_exit_1_with_an_empty_object_is_a_process_failure() -> None:
    r = read(1, "{}", "")
    assert isinstance(r.outcome, ProcessFailure)
    assert (r.cost_usd, r.turns, r.models) == (None, None, ())


def test_read_exit_1_with_empty_stdout_keeps_the_text_of_stderr() -> None:
    r = read(1, "", "boom happened\n")
    assert isinstance(r.outcome, ProcessFailure) and "boom happened" in r.outcome.detail


def test_read_exit_0_with_is_error_true_is_a_reported_error() -> None:
    r = read(0, json.dumps({"is_error": True, "result": "bad", "subtype": "x"}), "")
    assert r.outcome == ReportedError(message="bad", kind="x")


@pytest.mark.parametrize("exit_code", [0, 1])
def test_read_a_result_whose_subtype_is_an_error_is_a_reported_error_even_when_is_error_is_false(exit_code: int) -> None:
    r = read(exit_code, json.dumps({"is_error": False, "subtype": "error_during_execution", "result": "it broke", "total_cost_usd": 0.5, "num_turns": 3}), "")
    assert r.outcome == ReportedError(message="it broke", kind="error_during_execution")
    assert (r.cost_usd, r.turns) == (0.5, 3)


def test_read_a_subtype_error_without_a_text_result_has_an_empty_message() -> None:
    assert read(0, json.dumps({"subtype": "error_max_turns"}), "").outcome == ReportedError(message="", kind="error_max_turns")


def test_read_a_subtype_that_is_not_an_error_is_no_error() -> None:
    assert read(0, json.dumps({"subtype": "success", "result": "hi"}), "").outcome == Answered(text="hi")


def test_read_a_null_model_usage_is_no_models_and_not_an_invalid_response() -> None:
    r = read(0, json.dumps({"result": "hi", "modelUsage": None}), "")
    assert r.outcome == Answered(text="hi") and r.models == ()


def test_read_unknown_cost_stays_none_never_zero() -> None:
    r = read(0, json.dumps({"result": "hi"}), "")
    assert r.outcome == Answered(text="hi") and (r.cost_usd, r.turns, r.models) == (None, None, ())


def test_read_an_empty_answer_is_an_answer() -> None:
    assert read(0, json.dumps({"result": ""}), "").outcome == Answered(text="")


# ---- run: a real process, a fake `claude` first on PATH -------------------------------------------------

def fake(folder: pathlib.Path, script: str) -> None:
    folder.mkdir(exist_ok=True)
    path = folder / "claude"
    path.write_text("#!/bin/sh\n" + script)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def replaying(folder: pathlib.Path, name: str) -> None:
    fake(folder, f'cat "{CAPTURES}/{name}.stdout"\ncat "{CAPTURES}/{name}.stderr" >&2\nexit "$(cat "{CAPTURES}/{name}.exit")"\n')


def on_path(monkeypatch: pytest.MonkeyPatch, folder: pathlib.Path) -> None:
    monkeypatch.setenv("PATH", f"{folder}:{os.environ['PATH']}")


@pytest.mark.parametrize("name", ["answered", "answered-system", "bad-model", "max-turns", "no-token", "bad-token", "bad-flag", "empty-prompt"])
def test_run_gives_a_receipt_that_keeps_the_output_word_for_word(name: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    replaying(tmp_path / "bin", name)
    on_path(monkeypatch, tmp_path / "bin")
    code, out, err = capture(name)
    req = Request(prompt="hi", model="m")
    receipt = run(req)
    expected = read(code, out, err)
    assert (receipt.exit_code, receipt.stdout, receipt.stderr) == (code, out, err)
    assert receipt.outcome == expected.outcome
    assert (receipt.cost_usd, receipt.turns, receipt.models) == (expected.cost_usd, expected.turns, expected.models)
    assert receipt.request == req
    assert receipt.command[:2] == ("claude", "-p") and receipt.command[2] == "hi"
    assert len(receipt.id) == 32 and int(receipt.id, 16) >= 0
    assert receipt.started.tzinfo is not None and receipt.started.utcoffset() == timezone.utc.utcoffset(None)
    assert receipt.seconds >= 0


def test_run_answered_is_answered(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    replaying(tmp_path / "bin", "answered")
    on_path(monkeypatch, tmp_path / "bin")
    r = run(Request(prompt="hi", model="m"))
    assert r.outcome == Answered(text="ok") and r.exit_code == 0 and r.models == HAIKU


def test_each_run_has_its_own_id(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    replaying(tmp_path / "bin", "answered")
    on_path(monkeypatch, tmp_path / "bin")
    assert run(Request(prompt="a", model="m")).id != run(Request(prompt="a", model="m")).id


def test_run_stops_the_process_at_the_deadline(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake(tmp_path / "bin", "echo started\nexec sleep 30\n")
    on_path(monkeypatch, tmp_path / "bin")
    t = time.monotonic()
    r = run(Request(prompt="hi", model="m", timeout=1))
    assert time.monotonic() - t < 10
    assert r.outcome == TimedOut(seconds=1) and r.exit_code is None
    assert r.stdout == "started\n" and 1 <= r.seconds < 10
    assert (r.cost_usd, r.turns, r.models) == (None, None, ())


def test_run_stops_a_child_of_the_process_too(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake(tmp_path / "bin", "sleep 30\n")      # the shell waits on a child that holds the output open
    on_path(monkeypatch, tmp_path / "bin")
    t = time.monotonic()
    assert run(Request(prompt="hi", model="m", timeout=1)).outcome == TimedOut(seconds=1)
    assert time.monotonic() - t < 10


def test_run_without_the_command_is_a_process_failure(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "empty").mkdir()
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    r = run(Request(prompt="hi", model="m"))
    assert isinstance(r.outcome, ProcessFailure) and "claude" in r.outcome.detail
    assert (r.exit_code, r.stdout, r.stderr, r.cost_usd, r.turns, r.models) == (None, "", "", None, None, ())
    assert r.command[0] == "claude"


def recorder(folder: pathlib.Path, record: pathlib.Path) -> None:
    fake(folder, f'pwd > "{record}"\nls -A | wc -l >> "{record}"\nfor a in "$@"; do printf "%s\\n" "$a" >> "{record}"; done\necho \'{{"result":"ok"}}\'\n')


def test_run_passes_the_flags_and_runs_in_an_empty_folder(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    record = tmp_path / "record.txt"
    recorder(tmp_path / "bin", record)
    on_path(monkeypatch, tmp_path / "bin")
    r = run(Request(prompt="the question", model="some-model"))
    lines = record.read_text().splitlines()
    assert lines[1] == "0" and lines[0] != str(tmp_path) and not pathlib.Path(lines[0]).exists()      # empty, and gone afterwards
    assert tuple(lines[2:]) == r.command[1:]
    assert r.command == ("claude", "-p", "the question", "--model", "some-model", "--max-turns", "1", "--output-format", "json",
                         "--tools", "", "--disallowedTools", "mcp__*", "--disable-slash-commands", "--no-session-persistence")
    assert r.outcome == Answered(text="ok")


def test_run_with_tools_a_system_text_and_a_folder(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    record = tmp_path / "record.txt"
    recorder(tmp_path / "bin", record)
    on_path(monkeypatch, tmp_path / "bin")
    work = tmp_path / "work"
    work.mkdir()
    (work / "f.txt").write_text("x")
    r = run(Request(prompt="p", model="m", tools=("Read", "Grep"), max_turns=4, system="be brief", cwd=str(work)))
    lines = record.read_text().splitlines()
    assert lines[0] == str(work.resolve()) and lines[1] == "1"
    assert r.command == ("claude", "-p", "p", "--model", "m", "--max-turns", "4", "--output-format", "json",
                         "--tools", "Read,Grep", "--disallowedTools", "mcp__*", "--disable-slash-commands", "--no-session-persistence",
                         "--allowedTools", "Read,Grep", "--system-prompt", "be brief")
    assert "--resume" not in r.command


def test_run_does_not_retry(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    count = tmp_path / "count"
    fake(tmp_path / "bin", f'echo x >> "{count}"\necho boom >&2\nexit 1\n')
    on_path(monkeypatch, tmp_path / "bin")
    r = run(Request(prompt="hi", model="m"))
    assert count.read_text() == "x\n" and isinstance(r.outcome, ProcessFailure) and r.exit_code == 1 and r.stderr == "boom\n"


def test_a_receipt_and_its_outcome_are_frozen() -> None:
    with pytest.raises(Exception):
        Answered(text="a").text = "b"  # type: ignore[misc]


@pytest.mark.parametrize("outcome", [Answered(text="t"), ReportedError(message="m", kind=None), TimedOut(seconds=3), ProcessFailure(detail="d"), InvalidResponse(detail="d")])
def test_a_receipt_survives_its_own_json_with_the_same_kind_of_outcome(outcome: object) -> None:
    from datetime import datetime
    from infra.claude import Receipt
    req = Request(prompt="p", model="m")
    r = Receipt(id="i", started=datetime.now(timezone.utc), seconds=1.0, request=req, command=("claude",), exit_code=0, stdout="", stderr="",
                outcome=outcome, cost_usd=None, turns=None, models=())  # type: ignore[arg-type]
    assert Receipt.model_validate_json(r.model_dump_json()) == r
