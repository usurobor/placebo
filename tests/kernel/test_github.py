import json
import pathlib
import subprocess

import pytest

from core import execution
from kernel import github

PACKAGE = "fakeops"
ZERO = "0" * 40


def git(cwd: pathlib.Path, *a: str) -> str:
    r = subprocess.run(["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def commit(root: pathlib.Path, files: dict[str, str | None]) -> str:
    """One commit writing these files; None removes one. Returns its sha."""
    for path, text in files.items():
        if text is None:
            (root / path).unlink()
        else:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "chore: a commit", "--allow-empty")
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def repo(fake: pathlib.Path) -> pathlib.Path:
    """The `fake` package as a git repository with one commit, the operations `good`, `refuses` and `raises` and a request file for each."""
    git(fake, "init", "-q", "-b", "main")
    commit(fake, {f"{PACKAGE}/{n}/REQUEST.md": f"first line\nask {n}\n" for n in ("good", "refuses", "raises")})
    return fake


def push_event(root: pathlib.Path, before: str, sha: str) -> dict[str, str]:
    event = root / "event.json"
    event.write_text(json.dumps({"before": before, "pusher": {"name": "x"}}))
    return {"GITHUB_EVENT_NAME": "push", "GITHUB_SHA": sha, "GITHUB_EVENT_PATH": str(event)}


def asked_by(root: pathlib.Path, environ: dict[str, str]) -> tuple[str, ...] | github.Unclear:
    return github.operations_asked(root, environ, PACKAGE)


# ---- which operations were asked ---------------------------------------------------------------------------------

def test_a_push_asks_for_the_request_files_added_or_modified_between_before_and_the_pushed_sha(repo: pathlib.Path) -> None:
    before = git(repo, "rev-parse", "HEAD")
    sha = commit(repo, {f"{PACKAGE}/good/REQUEST.md": "changed\n", f"{PACKAGE}/new/REQUEST.md": "added\n", f"{PACKAGE}/good/other.md": "x"})
    assert asked_by(repo, push_event(repo, before, sha)) == ("good", "new")


def test_a_push_with_a_deleted_request_file_asks_for_nothing_of_it(repo: pathlib.Path) -> None:
    before = git(repo, "rev-parse", "HEAD")
    sha = commit(repo, {f"{PACKAGE}/good/REQUEST.md": None, f"{PACKAGE}/refuses/REQUEST.md": "again\n"})
    assert asked_by(repo, push_event(repo, before, sha)) == ("refuses",)


def test_a_push_that_changes_no_request_file_asks_for_nothing(repo: pathlib.Path) -> None:
    before = git(repo, "rev-parse", "HEAD")
    assert asked_by(repo, push_event(repo, before, commit(repo, {"README.md": "x"}))) == ()


def test_a_push_with_several_commits_asks_for_every_operation_changed_in_the_range(repo: pathlib.Path) -> None:
    before = git(repo, "rev-parse", "HEAD")
    commit(repo, {f"{PACKAGE}/good/REQUEST.md": "one\n"})
    sha = commit(repo, {f"{PACKAGE}/raises/REQUEST.md": "two\n"})
    assert asked_by(repo, push_event(repo, before, sha)) == ("good", "raises")


def test_a_before_sha_that_cannot_be_diffed_falls_back_to_the_last_commit(repo: pathlib.Path) -> None:
    commit(repo, {f"{PACKAGE}/good/REQUEST.md": "older\n"})
    sha = commit(repo, {f"{PACKAGE}/raises/REQUEST.md": "last\n"})
    assert asked_by(repo, push_event(repo, ZERO, sha)) == ("raises",)


def test_an_event_that_is_missing_or_not_json_has_no_before_sha_and_falls_back_too(repo: pathlib.Path) -> None:
    sha = commit(repo, {f"{PACKAGE}/raises/REQUEST.md": "last\n"})
    base = {"GITHUB_EVENT_NAME": "push", "GITHUB_SHA": sha}
    assert asked_by(repo, {**base}) == ("raises",)
    assert asked_by(repo, {**base, "GITHUB_EVENT_PATH": str(repo / "nowhere.json")}) == ("raises",)
    (repo / "bad.json").write_text("not json")
    assert asked_by(repo, {**base, "GITHUB_EVENT_PATH": str(repo / "bad.json")}) == ("raises",)


def test_when_neither_range_can_be_diffed_the_reason_is_given(tmp_path: pathlib.Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    only = commit(tmp_path, {f"{PACKAGE}/a/REQUEST.md": "x\n"})
    out = asked_by(tmp_path, push_event(tmp_path, ZERO, only))
    assert isinstance(out, github.Unclear) and out.reason.startswith("git could not tell which request files changed: ")


def test_a_manual_run_asks_for_the_name_given_as_input(repo: pathlib.Path) -> None:
    assert asked_by(repo, {"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": "good"}) == ("good",)
    assert asked_by(repo, {"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": ""}) == ()
    assert asked_by(repo, {"GITHUB_EVENT_NAME": "workflow_dispatch"}) == ()


# ---- main ----------------------------------------------------------------------------------------------------------

def stand_in_for_core(monkeypatch: pytest.MonkeyPatch, reasons: dict[str, str | None]) -> list[tuple[str, execution.Environment]]:
    given: list[tuple[str, execution.Environment]] = []

    def run(operation: object, *, name: str, env: execution.Environment) -> execution.Outcome:
        given.append((name, env))
        return execution.Outcome(final_state=execution.State.PUSHED, shown_reason=reasons.get(name), record_path=f"{PACKAGE}/{name}/runs/x/record.jsonl")
    monkeypatch.setattr(execution, "run", run)
    return given


def test_main_makes_the_call_the_cli_makes_with_the_remote_origin_and_the_last_line_of_the_request(repo: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    given = stand_in_for_core(monkeypatch, {})
    assert github.main({"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": "good"}, repo, PACKAGE) == 0
    assert given == [("good", execution.Environment(root=str(repo), remote="origin", request="ask good", operations=PACKAGE))]
    assert capsys.readouterr().out == f"good: succeeded; record: {PACKAGE}/good/runs/x/record.jsonl\n"
    configured = [subprocess.run(["git", "-C", str(repo), "config", "--local", "--get", k], capture_output=True, text=True).stdout.strip() for k in ("user.name", "user.email")]
    assert configured == ["github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com"]


def test_main_of_a_manual_run_with_no_request_file_gives_an_empty_request(repo: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (repo / PACKAGE / "good" / "REQUEST.md").unlink()
    given = stand_in_for_core(monkeypatch, {})
    assert github.main({"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": "good"}, repo, PACKAGE) == 0
    assert given[0][1].request == ""


def test_main_writes_each_line_to_the_summary_file_when_there_is_one_and_exits_1_if_any_run_did_not_succeed(repo: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    stand_in_for_core(monkeypatch, {"refuses": "not today"})
    before = git(repo, "rev-parse", "HEAD")
    sha = commit(repo, {f"{PACKAGE}/good/REQUEST.md": "a\n", f"{PACKAGE}/refuses/REQUEST.md": "b\n"})
    summary = repo / "summary.md"
    summary.write_text("earlier\n")
    assert github.main({**push_event(repo, before, sha), "GITHUB_STEP_SUMMARY": str(summary)}, repo, PACKAGE) == 1
    lines = [f"good: succeeded; record: {PACKAGE}/good/runs/x/record.jsonl", f"refuses: stopped: not today; record: {PACKAGE}/refuses/runs/x/record.jsonl"]
    assert capsys.readouterr().out.splitlines() == lines
    assert summary.read_text().splitlines() == ["earlier", *lines]


def test_main_without_a_summary_variable_writes_no_file_and_a_core_failure_goes_to_stderr_and_the_summary(repo: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    def broken(operation: object, **kw: object) -> execution.Outcome:
        raise OSError("disk full")
    monkeypatch.setattr(execution, "run", broken)
    summary = repo / "summary.md"
    assert github.main({"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": "good"}, repo, PACKAGE) == 1
    assert not summary.exists() and capsys.readouterr().err == "good: core failed: OSError: disk full\n"
    assert github.main({"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": "good", "GITHUB_STEP_SUMMARY": str(summary)}, repo, PACKAGE) == 1
    assert summary.read_text() == "good: core failed: OSError: disk full\n"


def test_main_with_nothing_asked_says_so_runs_nothing_and_exits_0(repo: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    given = stand_in_for_core(monkeypatch, {})
    before = git(repo, "rev-parse", "HEAD")
    assert github.main(push_event(repo, before, commit(repo, {"README.md": "x"})), repo, PACKAGE) == 0
    assert given == [] and capsys.readouterr().out == "No request file was added or changed; nothing to run.\n"


def test_main_of_a_name_with_no_operation_is_an_error_in_plain_words_and_runs_none_of_the_others(repo: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    given = stand_in_for_core(monkeypatch, {})
    assert github.main({"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": "good nothing"}, repo, PACKAGE) == 1
    assert given == [] and capsys.readouterr().err == f"kernel: no operation {PACKAGE}/nothing\n"


def test_main_says_why_when_it_cannot_tell_which_request_files_changed(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    only = commit(tmp_path, {"README.md": "x"})
    assert github.main(push_event(tmp_path, ZERO, only), tmp_path, PACKAGE) == 1
    assert capsys.readouterr().err.startswith("kernel: git could not tell which request files changed: ")


def test_main_stops_when_the_bot_identity_cannot_be_set(fake: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    given = stand_in_for_core(monkeypatch, {})      # `fake` is not a git repository: git refuses to write its configuration
    assert github.main({"GITHUB_EVENT_NAME": "workflow_dispatch", "INPUT_OP": "good"}, fake, PACKAGE) == 1
    assert given == [] and capsys.readouterr().err.startswith("kernel: git config user.name failed: ")


# ---- one real run ------------------------------------------------------------------------------------------------

def test_a_push_that_changes_one_request_file_runs_that_operation_alone_and_its_record_reaches_the_remote(repo: pathlib.Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    bare = tmp_path_factory.mktemp("remote") / "origin.git"
    git(repo, "init", "-q", "--bare", "-b", "main", str(bare))
    git(repo, "remote", "add", "origin", str(bare))
    git(repo, "push", "-q", "origin", "main")
    before = git(repo, "rev-parse", "HEAD")
    sha = commit(repo, {f"{PACKAGE}/good/REQUEST.md": "first line\nplease do it\n"})
    assert github.main(push_event(repo, before, sha), repo, PACKAGE) == 0
    assert git(bare, "rev-parse", "main") == git(repo, "rev-parse", "HEAD")
    recorded = git(bare, "ls-tree", "-r", "--name-only", "main").splitlines()
    assert [p for p in recorded if "/runs/" in p and p.endswith("record.jsonl")] == [p for p in recorded if p.startswith(f"{PACKAGE}/good/runs/")]
    assert not [p for p in recorded if p.startswith(f"{PACKAGE}/refuses/runs/") or p.startswith(f"{PACKAGE}/raises/runs/")]
    started = json.loads(git(bare, "show", f"main:{[p for p in recorded if p.endswith('record.jsonl')][0]}").splitlines()[0])
    assert started["name"] == "good" and started["request"] == "please do it"
    assert (repo / "seen.txt").read_text() == "good|please do it"
