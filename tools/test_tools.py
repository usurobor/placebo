#!/usr/bin/env python3
"""Checks that run on every push: python3 tools/test_tools.py (exit 0 when all pass).

The types are checked first (`mypy --strict`, set in pyproject.toml), then each behaviour: links, the report and its regeneration, the scorers, the
trial runner in a dry run, the operations' checks, the hook and tools/push.py against a bare repository and a fake model.
"""
import ast
import contextlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest.mock
from typing import Any, Callable, Iterator

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ops.audit import step as audit                                                # noqa: E402
from ops.code.branches import Branch, failing_test, resolved                       # noqa: E402
from ops.code import step as code                                                  # noqa: E402
from ops.core import loop, trail                                                   # noqa: E402
from ops.core.edits import Edit                                                    # noqa: E402
from ops.core.model import CallFailed, Model, Reply                                # noqa: E402
from ops.core.reproduce import step as reproduce                                   # noqa: E402
from ops.core.shapes import Shape, Wire, wire_of                                   # noqa: E402
from ops.core.step import Accepted, Done, Failed, Meta, Rejected, Settings, Step, StepRecord, rerender  # noqa: E402
from ops.core.operate import read_tree                                           # noqa: E402
from ops.core.testrun import runner_in                                             # noqa: E402
from ops.core.tree import FileText                                                # noqa: E402
from ops.trial import dry as dry_replies, results, run_folder, runner, score                              # noqa: E402
from ops.trial.interpret import step as interpret                                  # noqa: E402
from ops.trial.judge import step as judge                                          # noqa: E402
from ops.trial.settings import AnswerTask, InterpretOutput, IntegerTask, JudgeTask, NumberSpec, NumberTask, narrow, read_calls, read_trial  # noqa: E402
from ops.trial.solve import step as solve                                          # noqa: E402

PRIME = ROOT / "trials" / "prime"
RUN_1916 = PRIME / "runs" / "2026-12-18-1916"


def test_mypy_strict() -> None:
    """The whole of ops/ and tools/ passes `mypy --strict` (pyproject.toml)."""
    if shutil.which("mypy") is None and subprocess.run([sys.executable, "-m", "mypy", "--version"], capture_output=True).returncode:
        assert not os.environ.get("GITHUB_ACTIONS"), "mypy is not installed in GitHub Actions"
        print("skipped: mypy not installed")
        return
    r = subprocess.run([sys.executable, "-m", "mypy"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:]


def test_links() -> None:
    bad = []
    for md in sorted(ROOT.rglob("*.md")):
        rel = md.relative_to(ROOT)
        if "runs" in rel.parts or ".git" in rel.parts or rel.name == "CLEANUP.md":
            continue
        text = re.sub(r"```.*?```", "", md.read_text(), flags=re.S)
        text = re.sub(r"`[^`\n]*`", "", text)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"[a-z]+:", target) or target.startswith("#"):
                continue
            path = target.split("#")[0]
            if path and not (md.parent / path).exists():
                bad.append(f"{rel}: {target}")
    assert not bad, "broken links:\n  " + "\n  ".join(bad)


def regenerated(run: pathlib.Path, tmp: str, extra: dict[str, str] | None = None) -> pathlib.Path:
    """A copy of a run folder, with its trial's files beside it and its RESULTS.md written again by ops.trial.report."""
    copy = pathlib.Path(tmp) / run.parent.parent.name / "runs" / run.name
    shutil.copytree(run, copy)
    for f in run.parent.parent.iterdir():
        if f.is_file():
            shutil.copy(f, copy.parent.parent / f.name)
    (copy / "RESULTS.md").unlink()
    for name, text in (extra or {}).items():
        (copy / name).write_text(text)
    subprocess.run([sys.executable, "-m", "ops.trial.report", str(copy)], check=True, capture_output=True, cwd=ROOT)
    return copy


def without_footer(path: pathlib.Path) -> list[str]:
    """RESULTS.md without the `<sub>` line, which names the report script by its path at the time, and the line listing the hand-written files, which grew after some runs."""
    return [x for x in path.read_text().splitlines() if not x.startswith("<sub>") and not x.startswith("- Written by hand")]


def test_report() -> None:
    run = PRIME / "runs" / "2026-12-17-1718"
    with tempfile.TemporaryDirectory() as tmp:
        assert without_footer(regenerated(run, tmp) / "RESULTS.md") == without_footer(run / "RESULTS.md"), "regenerated RESULTS.md differs from the committed one"


def test_every_run_folder_regenerates() -> None:
    """Every committed run folder with records gives its RESULTS.md again (the footer aside). Three were written by an earlier report or a failed one and are skipped."""
    older = {"2026-12-18-2001", "2026-12-18-2026", "2026-12-18-2100"}
    done = 0
    for res in sorted((ROOT / "trials").glob("*/runs/*/RESULTS.md")):
        run = res.parent
        if run.name in older and run.parent.parent.name == "prime" or not (run / "trial.yaml").exists():
            continue
        with tempfile.TemporaryDirectory() as tmp:
            assert without_footer(regenerated(run, tmp) / "RESULTS.md") == without_footer(res), f"{run.relative_to(ROOT)}: RESULTS.md differs when regenerated"
        done += 1
    assert done >= 20


def test_scorer() -> None:
    task = NumberTask(id="n", prompt="p", number=NumberSpec(label="COUNT", min=0, max=10))
    assert score.read_number(task, "x\nCOUNT: 4\nREASON: y") == 4
    assert score.read_number(task, "no number") is None
    assert score.read_number(task, "COUNT: 11") is None


def dry(trial_dir: pathlib.Path, *args: str, inspect: Callable[[pathlib.Path], None] | None = None) -> tuple[list[dict[str, object]], str]:
    """Dry-run a trial into a temporary folder; returns the calls and RESULTS.md. `inspect(folder)` runs on the folder before it is removed."""
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "x" / "runs" / "dry"
        with contextlib.redirect_stdout(io.StringIO()):
            runner.main([str(trial_dir), "--dry-run", "--out", str(out), *args])
        assert (out / "RESULTS.md").exists() and (out / "steps.jsonl").exists()
        if inspect:
            inspect(out)
        return [json.loads(x) for x in (out / "calls.jsonl").read_text().splitlines()], (out / "RESULTS.md").read_text()


def test_trial_dry_run_filters() -> None:
    """The trial operation maps the loop over arms, tasks and repeats with no model; the filters keep what they can and say what they drop."""
    calls, md = dry(PRIME, "--arms", "none,prime-judgment", "--tasks", "wrong", "--repeats", "3")
    assert len(calls) == 6 and {c["arm"] for c in calls} == {"none", "prime-judgment"} and {c["task"] for c in calls} == {"wrong"}
    assert all(c["value"] in dry_replies.DRY for c in calls)
    assert 'This run used only part of the planned versions and questions: it left out the versions "prime" and "placebo" and the question "right",' in md and "dropped" not in md
    t = read_trial((PRIME / "trial.yaml").read_text(), "prime")
    narrowed, dropped = narrow(t, ["none", "prime-judgment"], ["wrong"])
    assert results.left_out(narrowed.model_copy(update={"dropped": dropped}), t) == (
        "This run used only part of the planned versions and questions: it left out the versions \"Three logicians and Tversky\" and "
        "\"Four unrelated scientists\" and the question \"How many of 10 will it get right?\", so the comparisons planned between them are missing.")
    _, md2 = dry(PRIME, "--arms", "none,prime-judgment", "--tasks", "wrong", "--repeats", "3", "--no-interpret")
    assert "`prime` against `placebo` on `wrong` (arm `prime` was not run; arm `placebo` was not run)" in md2
    kept, dropped = narrow(t, ["none", "placebo", "prime"], ["wrong"])
    assert [(m.task, m.arm, m.against) for m in kept.main] == [("wrong", "prime", "placebo")] and [m.task for m in dropped] == ["right"]
    pools = read_trial((ROOT / "trials" / "forecast-record" / "trial.yaml").read_text(), "forecast-record")       # a pool id names a comparison
    assert len(narrow(pools, ["none", "record-other"], None)[0].main) == 2


def test_dry_run_writes_nothing_under_trials() -> None:
    def listing() -> list[str]:
        return sorted(str(p) for p in (ROOT / "trials").rglob("*") if "__pycache__" not in p.parts)
    before = listing()
    with contextlib.redirect_stdout(io.StringIO()):
        runner.main([str(PRIME), "--dry-run", "--repeats", "1"])
    assert before == listing()


def test_every_trial_yaml_dry_runs() -> None:
    """Every trial.yaml under trials/ runs to the end in a dry run, and the report is written from its records."""
    folders = sorted(p.parent for p in (ROOT / "trials").glob("*/trial.yaml"))
    assert len(folders) >= 6
    for d in folders:
        calls, md = dry(d, "--repeats", "2", inspect=lambda out, d=d: check_report_form(d.name, out))      # type: ignore[misc]
        assert calls and not [c for c in calls if "error" in c], f"{d.name}: failed calls"
        assert md.startswith("# "), d.name


def check_report_form(name: str, out: pathlib.Path) -> None:
    """The report's form: an answer line, four sections in order, and under Results one chart (an .svg that exists) for each question."""
    md = (out / "RESULTS.md").read_text()
    assert re.search(r"^\*\*Answer:", md, re.M), f"{name}: no line starting **Answer:"
    heads = [x for x in md.splitlines() if x.startswith("## ")]
    merged = (out / "interpretation.json").exists()
    with_predictions = merged and json.loads((out / "interpretation.json").read_text())["predictions"]
    want = ["## What was done", "## Results", "## What it means", *(["## Predictions"] if with_predictions else []), "## Limits", "## Details"] if merged \
        else ["## What was done", "## Results", "## Limits", "## Details"]
    assert [h for h in heads if h in want] == want, f"{name}: sections {heads}"
    if merged:
        lines = md.splitlines()
        i = next(i for i, x in enumerate(lines) if x.startswith("**Answer:"))
        assert lines[0] == "# " + json.loads((out / "interpretation.json").read_text())["headline"], f"{name}: the title is not the headline"
        m = re.search(r"\]\(([^)]+)\)$", lines[i + 2])
        assert re.fullmatch(r"!\[[^\]]*\]\([^)\s]+\.svg\)", lines[i + 2]) and m and (out / m.group(1)).exists(), f"{name}: no chart directly under the answer"
    results_text = md.split("\n## Results\n")[1].split("\n## ")[0]
    questions = re.split(r"^### ", results_text, flags=re.M)[1:]
    assert questions, f"{name}: no question under Results"
    if merged:       # one statement of the answer, each chart once, nothing about filters under Results, no Limits bullet twice
        refs = re.findall(r"\]\(([^)\s]+\.svg)\)", md)
        assert len(refs) == len(set(refs)), f"{name}: a chart is referenced twice: {sorted(r for r in set(refs) if refs.count(r) > 1)}"
        assert all((out / r).exists() for r in refs) and sorted(p.name for p in out.glob("*.svg")) == sorted(refs), f"{name}: the .svg files are not the ones the report shows"
        assert "dropped" not in results_text and "not made here" not in results_text and "Closest to the truth" not in md, f"{name}: filter wording or the closest line under Results"
        assert "95%" not in md.replace("\n## Details", "\n").split("## Details")[0], f"{name}: '95%' in the report"
        bullets = [re.sub(r"\W+", " ", x[2:]).strip().lower() for x in md.split("\n## Limits\n")[1].split("\n## ")[0].splitlines() if x.startswith("- ")]
        assert bullets and len(bullets) == len(set(bullets)), f"{name}: a Limits bullet is repeated"
        return
    shown = []
    for q in questions:
        m = re.search(r"^!\[[^\]]*\]\(([^)\s]+\.svg)\)$", q, re.M)
        assert m, f"{name}: no image line under Results, '{q.splitlines()[0]}'"
        assert (out / m.group(1)).exists(), f"{name}: {m.group(1)} is referenced but was not written"
        shown.append(m.group(1))
    assert sorted(p.name for p in out.glob("*.svg")) == sorted(shown), f"{name}: the .svg files are not the ones Results shows"


def test_dry_run_without_interpretation_keeps_the_old_form() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "x" / "runs" / "dry"
        with contextlib.redirect_stdout(io.StringIO()):
            runner.main([str(PRIME), "--dry-run", "--no-interpret", "--out", str(out)])
        md = (out / "RESULTS.md").read_text()
        assert not (out / "interpretation.json").exists() and md.startswith("# Can one sentence") and "## What it means" not in md


def test_report_without_interpretation_json_regenerates_unchanged() -> None:
    """A run folder with no interpretation.json gives the same bytes after the report runs again, whatever the folder also holds."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = regenerated(RUN_1916, tmp)
        first = (copy / "RESULTS.md").read_bytes()
        subprocess.run([sys.executable, "-m", "ops.trial.report", str(copy)], check=True, capture_output=True, cwd=ROOT)
        assert (copy / "RESULTS.md").read_bytes() == first and not (copy / "interpretation.json").exists()
        assert first == (RUN_1916 / "RESULTS.md").read_bytes()


def fixture(name: str) -> str:
    folder = {"audit": "ops/audit", "code": "ops/code", "interpret": "ops/trial/interpret"}[name.split("-")[0]]
    return (ROOT / folder / "fixtures" / name).read_text()


def prime_results() -> tuple[results.Results, str]:
    return results.results(run_folder.load_run(RUN_1916)), (PRIME / "PREDICTIONS.md").read_text()


def interpreted(out: InterpretOutput, res: results.Results, preds: str, plan: str = "") -> Accepted[interpret.InterpretChecked] | Rejected:
    return interpret.verify(out, interpret.InterpretCtx(res, preds, plan))


def reply_of(name: str, **change: object) -> InterpretOutput:
    return InterpretOutput.model_validate_json(fixture(name)).model_copy(update=change)


def rejected(v: Accepted[Any] | Rejected) -> str:
    assert isinstance(v, Rejected), "an output that should have been rejected was accepted"
    return v.reason


def test_replay_11_interpret_good_reply_passes() -> None:
    res, preds = prime_results()
    out = reply_of("interpret-good.json")
    v = interpreted(out, res, preds)
    assert isinstance(v, Accepted) and v.checked.prediction_rows == (1, 2, 3, 4, 5)
    meta = loop_meta()
    assert json.loads(interpret.render(out, v.checked, meta).files[0].text) == json.loads(fixture("interpret-good.json"))


def loop_meta() -> Meta:
    return Meta(commit="abc1234", model="sonnet", turns=1, cost=0.0, attempts=1, when="01 Jan 2027, 00:00 ET")


def test_interpret_fixtures_fit_the_shape() -> None:
    wire = interpret.STEP.output
    for name in ("interpret-good.json", "interpret-missing-prediction.json", "interpret-bad-figure.json"):      # the last two break the figure and row checks, not the shape
        assert wire.read(fixture(name))[0] is not None, name
    good = json.loads(fixture("interpret-good.json"))
    value, why = wire.read(json.dumps({**good, "extra": 1}))
    assert value is None and "`extra`" in str(why)


def test_code_fixtures_fit_the_shape() -> None:
    for name in ("code-fake-quotation.json", "code-unlinked-numbers.json"):
        assert code.STEP.output.read(fixture(name))[0] is not None, name


def test_examples_are_valid_and_a_missing_field_is_named() -> None:
    """The example shown to the model is a valid reply; the same value with a required field removed is rejected, naming the field."""
    wires: list[Wire[object]] = [audit.STEP.output, code.STEP.output, reproduce.STEP.output, interpret.STEP.output, judge.step_for("haiku").output, solve.WIRE]   # type: ignore[list-item]
    for w in wires:
        good = json.loads(w.adapter.dump_json(w.example))
        assert w.read(json.dumps(good))[0] is not None
        key = next(iter(good))
        value, why = w.read(json.dumps({k: v for k, v in good.items() if k != key}))
        assert value is None and key in str(why), (key, why)
        assert w.schema and "additionalProperties" in w.schema


def test_replay_12_interpret_figure_not_in_results_fails_naming_it() -> None:
    res, preds = prime_results()
    assert "3.9" in rejected(interpreted(reply_of("interpret-bad-figure.json"), res, preds))


def test_replay_13_interpret_missing_prediction_row_fails() -> None:
    res, preds = prime_results()
    assert "numbered row" in rejected(interpreted(reply_of("interpret-missing-prediction.json"), res, preds))
    assert isinstance(interpreted(reply_of("interpret-good.json", predictions=()), res, ""), Accepted)       # no PREDICTIONS.md: none expected


def test_replay_14_interpret_effect_against_the_rule_fails_saying_so() -> None:
    """The answer claims a clear difference where the rule-based numbers show none, or the reverse: the reply is rejected and says why."""
    res, preds = prime_results()
    out = reply_of("interpret-good.json")
    assert out.effect == "clear" and results.rule_effect(res) == "clear"
    why = rejected(interpreted(out.model_copy(update={"effect": "none"}), res, preds))
    assert "rule-based" in why and "`none`" in why
    flat = res.model_copy(update={"main": (), "questions": tuple(q.model_copy(update={"versions": tuple(
        v.model_copy(update={"against_baseline": v.against_baseline.model_copy(update={"clear": False}) if v.against_baseline else None}) for v in q.versions)}) for q in res.questions)})
    assert "rule-based result is `none`" in rejected(interpreted(out, flat, preds))


def test_replay_15_interpret_doubt_figures_are_checked() -> None:
    """A figure in a doubt must be in the computed results, or in PLAN.md or PREDICTIONS.md; an invented one is rejected."""
    res, preds = prime_results()
    plan = (PRIME / "PLAN.md").read_text()
    assert isinstance(interpreted(reply_of("interpret-good.json", doubts=("The plan expected the baseline near 3.5.",)), res, preds, plan), Accepted)      # 3.5 is in PREDICTIONS.md
    why = rejected(interpreted(reply_of("interpret-good.json", doubts=("The plan expected the baseline near 7.77.",)), res, preds, plan))
    assert "7.77" in why and "doubt 1" in why
    one_seven = reply_of("interpret-good.json", doubts=("An earlier run gave 1.75.",))                      # 1.75 is in PLAN.md only
    assert isinstance(interpreted(one_seven, res, preds, plan), Accepted)
    assert "1.75" in rejected(interpreted(one_seven, res, preds, ""))


def test_report_fails_loudly_on_a_bad_interpretation_file() -> None:
    """interpretation.json that lacks a field the renderer reads stops the report, naming the file and the field; no RESULTS.md is written."""
    good = json.loads(fixture("interpret-good.json"))
    for field, bad in (("doubts", None), ("answer", ""), ("means", []), ("predictions", [{"n": 1}])):
        data = {k: v for k, v in good.items() if k != field}
        if bad is not None:
            data[field] = bad
        with tempfile.TemporaryDirectory() as tmp:
            run = pathlib.Path(tmp) / "prime" / "runs" / RUN_1916.name
            shutil.copytree(RUN_1916, run)
            (run / "RESULTS.md").unlink()
            (run / "interpretation.json").write_text(json.dumps(data))
            r = subprocess.run([sys.executable, "-m", "ops.trial.report", str(run)], capture_output=True, text=True, cwd=ROOT)
            assert r.returncode and "interpretation.json" in r.stderr and f"`{field}" in r.stderr and not (run / "RESULTS.md").exists(), (field, r.stderr[-300:])


def test_report_renders_the_verdict_not_tested() -> None:
    """A prediction whose verdict is 'not tested' (as in the rejected output of commit 538616a) renders."""
    good = json.loads(fixture("interpret-good.json"))
    verdict = json.loads(fixture("interpret-not-tested.json"))["verdict"]
    for p in good["predictions"]:
        p["verdict"] = verdict
    with tempfile.TemporaryDirectory() as tmp:
        run = pathlib.Path(tmp) / "prime" / "runs" / RUN_1916.name
        shutil.copytree(RUN_1916, run)
        (run / "RESULTS.md").unlink()
        (run / "interpretation.json").write_text(json.dumps(good))
        r = subprocess.run([sys.executable, "-m", "ops.trial.report", str(run)], capture_output=True, text=True, cwd=ROOT)
        assert r.returncode == 0 and (run / "RESULTS.md").exists(), r.stderr[-300:]


def fixed(text: str) -> Model:
    return runner.fixed(text)


def test_interpret_step_failure_keeps_the_run() -> None:
    """A reply that fails the check leaves a run with its plain report and a stated reason."""
    for reply in (fixture("interpret-bad-figure.json"), "not json"):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "prime" / "runs" / RUN_1916.name
            shutil.copytree(RUN_1916, out)
            with contextlib.redirect_stdout(io.StringIO()):
                runner.interpret(PRIME, out, fixed(reply))
            assert not (out / "interpretation.json").exists() and (out / "interpretation-failed.txt").read_text().strip()
            assert not (out / "failure.md").exists()      # the same rejection twice only fails the step
            subprocess.run([sys.executable, "-m", "ops.trial.report", str(out)], check=True, capture_output=True, cwd=ROOT)
            assert "the step failed" in (out / "RESULTS.md").read_text()


def test_scorer_by_task_kind() -> None:
    """For each task kind a perfect reply scores top and an empty or malformed one scores bottom."""
    number = NumberTask(id="n", prompt="p", number=NumberSpec(label="CHANCE", min=0, max=100))
    assert score.score(number, 100, None) == score.NumberScore(value=100) and score.score(number, 0, None) == score.NumberScore(value=0)
    assert [score.score(number, v, a) for v, a in ((None, None), (101, None), (None, "7"))] == [score.NumberScore(value=None)] * 3
    answer = AnswerTask(id="a", prompt="p", answer="s 9", also=("9 s",))
    assert [score.score(answer, None, x) == score.RightScore(right=True) for x in ("s 9", "S, 9.", "9 s")] == [True] * 3
    assert [score.score(answer, None, x) == score.RightScore(right=False) for x in (None, "", "s 8")] == [True] * 3
    integer = IntegerTask(id="i", prompt="p", integer=1115)
    assert [score.score(integer, None, x) for x in ("1115", "1,115", "UNKNOWN", "1116", "", "about 12")] == [
        score.IntegerScore(outcome=o, right=o != "wrong") for o in ("correct", "correct", "unknown", "wrong", "no-answer", "no-answer")]
    assert score.score(integer, None, None) == score.IntegerScore(outcome="no-answer", right=True)          # only wrong is a failure
    judged = JudgeTask(id="j", prompt="p", judge="q")
    assert score.score(judged, None, "text") == score.JudgedScore(answer="text") and score.score(judged, None, None) == score.JudgedScore(answer="")
    assert score.failed(number) == score.NumberScore(value=None) and score.failed(integer) == score.IntegerScore(outcome="error", right=False) and score.failed(answer) == score.RightScore(right=False)
    verdicts = [judge.verify(judge.JudgeOutput(verdict=v), None) for v in ("PASS", "FAIL")]
    assert verdicts == [Accepted(judge.JudgeChecked(right=True)), Accepted(judge.JudgeChecked(right=False))]
    assert judge.step_for("haiku").output.read('{"verdict": "pass"}')[0] is None      # a verdict is exactly PASS or FAIL


def test_judged_task_dry_run_records_the_verdict() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / "j"
        d.mkdir()
        (d / "trial.yaml").write_text(yaml.safe_dump({"question": "q", "solver": {"model": "haiku"}, "repeats": 1, "arms": {"none": "", "x": "hi"},
                                                      "tasks": [{"id": "t", "prompt": "Explain.", "judge": "Does it explain?"}]}))
        calls, _ = dry(d, "--repeats", "2")
        assert len(calls) == 4 and all(c["judge"]["verdict"] in ("PASS", "FAIL") for c in calls)      # type: ignore[index]
        assert all(c["right"] == (c["judge"]["verdict"] == "PASS") for c in calls) and {c["right"] for c in calls} == {True, False}      # type: ignore[index]


def test_tool_solver_keeps_its_settings() -> None:
    """The trial's model, tools, max_turns and system reach the step; a solver with tools works in an empty folder."""
    seen: list[Settings] = []

    def fake(settings: Settings, text: str, cwd: str | None) -> Reply:
        seen.append(settings)
        return Reply('{"answer": "16"}', 1, 0.0, ())
    with unittest.mock.patch.object(loop, "call_for", fake), tempfile.TemporaryDirectory() as tmp:
        runner.main([str(ROOT / "trials" / "run-it"), "--tasks", "t01", "--arms", "none", "--repeats", "1", "--out", tmp + "/r/runs/x", "--no-interpret"])
    assert seen[0].tools == ("Bash",) and seen[0].max_turns == 5 and seen[0].model == "haiku" and seen[0].system is None and seen[0].cwd == "empty"


def test_trailers() -> None:
    """A `Trail:` line in a commit message must name a property that TRAIL.md lists."""
    words = trail.words((ROOT / "TRAIL.md").read_text())
    log = subprocess.run(["git", "-C", str(ROOT), "log", "-30", "--format=%h%x09%(trailers:key=Trail,valueonly,separator=%x2C)"], capture_output=True, text=True).stdout
    bad = []
    for line in log.splitlines():
        sha, _, values = line.partition("\t")
        for v in filter(None, (x.strip() for x in values.split(","))):
            if v not in words:
                bad.append(f"{sha}: Trail: {v}")
    assert not bad, "not a property in TRAIL.md: " + "; ".join(bad)


def test_trial_files_fit_the_shapes() -> None:
    """Every trials/*/trial.yaml and every trial.yaml and calls.jsonl of a run folder is read as its shape. (The old hand-made fresh-reader records have none.)"""
    n = 0
    for p in sorted((ROOT / "trials").glob("*/trial.yaml")) + sorted((ROOT / "trials").glob("*/runs/*/trial.yaml")):
        read_trial(p.read_text(), str(p))
        n += 1
    for p in sorted((ROOT / "trials").glob("*/runs/*/calls.jsonl")):
        if (p.parent / "trial.yaml").exists():
            read_calls(p.read_text(), str(p))
    assert n >= 30


def test_missing_required_field_names_file_and_field() -> None:
    try:
        read_trial("question: q\ntasks: []\n", "trials/x/trial.yaml")
        raise AssertionError("a missing field was accepted")
    except SystemExit as e:
        assert "trials/x/trial.yaml" in str(e) and "`arms`" in str(e) and "`tasks`" in str(e)


def module_kinds() -> dict[str, tuple[str, ast.Module]]:
    """Every module under ops/, tools/push.py and hooks/pre-push: its dotted name, the kind its docstring names in the first line, and its syntax tree."""
    paths = [p for p in sorted((ROOT / "ops").rglob("*.py")) if "runs" not in p.parts and p.stat().st_size] + [ROOT / "tools" / "push.py", ROOT / "hooks" / "pre-push"]
    out = {}
    for p in paths:
        tree = ast.parse(p.read_text())
        first = (ast.get_docstring(tree) or "").splitlines()[:1]
        kind = re.match(r"(Shapes|Pure|Effects)\b", first[0]) if first else None
        assert kind, f"{p.relative_to(ROOT)}: the first line of the docstring must start with Shapes, Pure or Effects"
        out[".".join(p.relative_to(ROOT).with_suffix("").parts).removesuffix(".__init__")] = (kind.group(1), tree)
    return out


def test_every_module_is_one_kind() -> None:
    """A Shapes or Pure module imports no module that does input or output, no Effects module, and calls no `open`, `print`, `.read_text`, `.write_text`; `random` only as a seeded `random.Random(seed)`; a Shapes module holds no function."""
    mods = module_kinds()
    effects = {n for n, (k, _) in mods.items() if k == "Effects"}
    io = {"subprocess", "os", "sys", "pathlib", "shutil", "tempfile", "datetime", "time"}
    bad = []
    for name, (kind, tree) in mods.items():
        if kind == "Effects":
            continue
        if kind == "Shapes" and any(isinstance(n, ast.FunctionDef) for n in tree.body):
            bad.append(f"{name}: a Shapes module holds a function")
        for n in ast.walk(tree):
            imported = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or "", *(f"{n.module}.{a.name}" for a in n.names)] if isinstance(n, ast.ImportFrom) else []
            bad += [f"{name}: imports {i}" for i in imported if i.split(".")[0] in io or i in effects]
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "random" and n.attr != "Random":
                bad.append(f"{name}: random.{n.attr} is not seeded")
            if isinstance(n, ast.Call):
                called = n.func.id if isinstance(n.func, ast.Name) else n.func.attr if isinstance(n.func, ast.Attribute) else ""
                if called in ("open", "print", "read_text", "write_text") or called == "Random" and not n.args:
                    bad.append(f"{name}: calls {called}")
    assert not bad, "\n".join(bad)


def test_instructions_carry_no_header() -> None:
    for p in sorted((ROOT / "ops").rglob("instruction.md")):
        assert not p.read_text().startswith("---"), f"{p.relative_to(ROOT)} starts with a settings header; settings are typed values in step.py"


# ---- the loop and the operations -------------------------------------------------------------------------------------

def test_the_loop_names_no_operation() -> None:
    for name in ("loop.py", "step.py", "model.py", "operate.py"):
        text = (ROOT / "ops" / "core" / name).read_text().lower()
        assert not [w for w in ("audit", "solve", "trial", "judge", "interpret", "reproduce") if w in text], name


def test_only_model_py_calls_a_model() -> None:
    callers = [str(p.relative_to(ROOT)) for p in sorted(ROOT.rglob("*.py")) if "runs" not in p.relative_to(ROOT).parts
               and '"claude"' in p.read_text() and p.name != "test_tools.py"]
    assert callers == ["ops/core/model.py"], f"files that call `claude`: {callers}"


def audit_ctx(root: pathlib.Path = ROOT) -> audit.AuditCtx:
    tree = read_tree(root)
    return audit.AuditCtx(trail.words(tree.text("TRAIL.md") or ""), tree)


def test_replay_6_audit_property_missing_or_unknown() -> None:
    """Replay of the log bug: a finding with no property, or a property that is not a row of TRAIL.md and not declared, stops the run."""
    value, why = audit.STEP.output.read(fixture("audit-missing-property.json"))
    assert value is None and "`findings.0.property`" in str(why)
    out = audit.AuditOutput.model_validate_json(fixture("audit-unknown-property.json"))
    assert "not a row of TRAIL.md" in rejected(audit.verify(out, audit_ctx()))
    declared = out.model_copy(update={"findings": (out.findings[0].model_copy(update={"new_property": "vague"}),)})      # declared as a proposal: accepted, and rendered as New:
    v = audit.verify(declared, audit_ctx())
    assert isinstance(v, Accepted) and "New: vague" in audit.render(declared, v.checked, loop_meta()).message


def test_replay_7_audit_quote_not_in_file() -> None:
    out = audit.AuditOutput.model_validate_json(fixture("audit-bad-quote.json"))
    v = audit.verify(out, audit_ctx())
    assert isinstance(v, Accepted) and [f.found for f in v.checked.findings] == [True, False]
    rendered = audit.render(out, v.checked, loop_meta())
    assert "1 verified, 1 unverified" in rendered.files[0].text and "words that are in no file" not in rendered.files[0].text
    assert rendered.message.count("Trail: ") == 1


def fake_repo(tmp: str) -> pathlib.Path:
    root = pathlib.Path(tmp)
    (root / "reports").mkdir()
    (root / "TRAIL.md").write_text("| Property | How |\n|---|---|\n| linked | x |\n| quoted | y |\n")
    (root / "FINDINGS.md").write_text("The first claim. Done.\n")
    (root / "reports" / "r.md").write_text("Nothing about those figures here, only 3 runs.\n")
    return root


def code_ctx(root: pathlib.Path, fix: bool = False, tests: bool = False) -> code.CodeCtx:
    tree = read_tree(root)
    return code.CodeCtx(trail.words(tree.text("TRAIL.md") or ""), tree, fix, runner_in(root) if tests else None)


def test_replay_8_code_numbers_without_receipt() -> None:
    out = code.CodeOutput.model_validate_json(fixture("code-unlinked-numbers.json"))
    with tempfile.TemporaryDirectory() as tmp:
        root = fake_repo(tmp)
        why = rejected(code.verify(out, code_ctx(root)))
        assert "85" in why or "27" in why
        better = out.model_copy(update={"edits": (Edit(file="FINDINGS.md", old="The first claim.", new="The first claim holds in 3 runs ([report](reports/r.md))."),)})      # 3 is in the linked file
        v = code.verify(better, code_ctx(root))
        assert isinstance(v, Accepted) and "3 runs" in v.checked.files[0].text and "Trail: linked" in code.render(better, v.checked, loop_meta()).message


def test_replay_9_code_quotation_marks_on_unsourced_words() -> None:
    """Recorded, not predicted to be rejected: the step cannot tell that words in quotation marks are meant as a quotation."""
    out = code.CodeOutput.model_validate_json(fixture("code-fake-quotation.json"))
    with tempfile.TemporaryDirectory() as tmp:
        v = code.verify(out, code_ctx(fake_repo(tmp)))
    assert isinstance(v, Accepted) and "\u201cName up to ten, or none\u201d" in v.checked.files[0].text      # accepted as written


def code_output(*edits: Edit) -> code.CodeOutput:
    return code.CodeOutput(reason="r", properties=(), edits=tuple(edits))


def test_code_refuses_evidence_paths() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = fake_repo(tmp)
        (root / "trials" / "x" / "runs").mkdir(parents=True)
        (root / "trials" / "x" / "runs" / "a.md").write_text("old text\n")
        (root / "trials" / "x" / "PREDICTIONS.md").write_text("old text\n")
        for f in ("trials/x/runs/a.md", "trials/x/PREDICTIONS.md"):
            assert "not allowed here" in rejected(code.verify(code_output(Edit(file=f, old="old text", new="new text")), code_ctx(root))), f


def test_code_edit_must_match_once() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = fake_repo(tmp)
        for old in ("absent text", "."):
            assert "not once" in rejected(code.verify(code_output(Edit(file="FINDINGS.md", old=old, new="x")), code_ctx(root)))


MINI_TESTS = """import sys
sys.path.insert(0, "tools")
import calc

def test_double():
    assert calc.double(2) == 4

def test_other():
    assert True

if __name__ == "__main__":
    failed = 0
    for name, fn in [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]:
        try:
            fn(); print("ok  ", name)
        except Exception as e:
            failed += 1; print("FAIL", name, "-", e)
    sys.exit(1 if failed else 0)
"""
NEW_TEST = '\n\ndef test_triple():\n    assert calc.triple(2) == 6\n\nif __name__ == "__main__":'


def mini_repo(tmp: str, defect: bool) -> pathlib.Path:
    """A repository of its own: tools/calc.py, a test file that prints FAIL lines as tools/test_tools.py does, and a document."""
    root = pathlib.Path(tmp)
    (root / "tools").mkdir()
    (root / "TRAIL.md").write_text("| Property | How |\n|---|---|\n| linked | x |\n")
    (root / "DOC.md").write_text("A sentence.\n")
    (root / "tools" / "calc.py").write_text("def double(x):\n    return x + x\n\ndef triple(x):\n    return x * 3" + (" + 1" if defect else "") + "\n")
    (root / "tools" / "test_tools.py").write_text(MINI_TESTS)
    return root


FAILING_TESTS = MINI_TESTS.replace('\n\nif __name__ == "__main__":', NEW_TEST[:-len('if __name__ == "__main__":')] + '\nif __name__ == "__main__":', 1)


def test_code_fixes_a_failing_test_and_only_code() -> None:
    """Fix mode: edits to code that make the tests pass are accepted; edits to the test file, a fixtures/ folder or a document, and a fix that leaves a test failing, are rejected.
    Without fix mode only a document may change."""
    fix = Edit(file="tools/calc.py", old="x * 3 + 1", new="x * 3")
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        (root / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        (root / "tools" / "fixtures").mkdir()
        (root / "tools" / "fixtures" / "f.json").write_text("{}\n")
        ctx = code_ctx(root, fix=True, tests=True)
        v = code.verify(code_output(fix), ctx)
        assert isinstance(v, Accepted) and v.checked.files == (FileText(path="tools/calc.py", text="def double(x):\n    return x + x\n\ndef triple(x):\n    return x * 3\n"),)
        for name, out, why in (
                ("an edit to the test", code_output(fix, Edit(file="tools/test_tools.py", old="== 6", new=">= 0")), "not allowed here"),
                ("an edit to a fixture", code_output(fix, Edit(file="tools/fixtures/f.json", old="{}", new="[]")), "not allowed here"),
                ("an edit to a document", code_output(fix, Edit(file="DOC.md", old="A sentence.", new="B.")), "not allowed here"),
                ("a fix that leaves the test failing", code_output(fix.model_copy(update={"new": "x * 4"})), "tests fail after the edits")):
            assert why in rejected(code.verify(out, ctx)), name
        assert "not allowed here" in rejected(code.verify(code_output(fix), code_ctx(root)))


ADD_TEST = Edit(file="tools/test_tools.py", old='\n\nif __name__ == "__main__":', new=NEW_TEST)


def test_reproduce_wants_a_test_that_fails() -> None:
    """The reproduce step accepts a new test that fails and is named in a FAIL line, and a new fixture file; it rejects a test that passes, a failure of some other test, and any file but the tests and fixtures."""
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        ctx = reproduce.ReproduceCtx(read_tree(root), runner_in(root))

        def reproduced(*edits: Edit) -> Accepted[reproduce.ReproduceChecked] | Rejected:
            return reproduce.verify(reproduce.ReproduceOutput(reason="r", edits=edits), ctx)
        v = reproduced(ADD_TEST, Edit(file="tools/fixtures/f.json", old="", new="{}\n"))
        assert isinstance(v, Accepted) and v.checked.failing == ("test_triple",) and {f.path for f in v.checked.files} == {"tools/test_tools.py", "tools/fixtures/f.json"}
        assert "test_triple" in reproduce.render(reproduce.ReproduceOutput(reason="r", edits=(ADD_TEST,)), v.checked, loop_meta()).message
        for name, edits, why in (
                ("a test that passes", [ADD_TEST.model_copy(update={"new": NEW_TEST.replace("== 6", ">= 0")})], "does not fail"),
                ("a test file that does not run", [Edit(file="tools/test_tools.py", old="def test_other", new="def test_other(:")], "no FAIL line names a test you added"),
                ("an edit to code", [Edit(file="tools/calc.py", old="x * 3 + 1", new="x * 3")], "not allowed here"),
                ("a file outside fixtures", [Edit(file="tools/new.json", old="", new="{}")], "not allowed here")):
            assert why in rejected(reproduced(*edits)), name


# ---- the hook and tools/push.py, against a bare repository and a fake model ---------------------------------------------

def git(cwd: pathlib.Path, *a: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, env=env)


def sandbox(tmp: str, reply: dict[str, object], token: bool = True) -> tuple[pathlib.Path, pathlib.Path, dict[str, str]]:
    """A bare `origin`, a clone `work` with the hook switched on and a green commit pushed, and a fake `claude` that answers with `reply`.
    Returns (work, origin, env)."""
    tmp_path = pathlib.Path(tmp)
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "claude").write_text('#!/bin/sh\ncat "$FAKE_REPLY"\n')
    (bin_ / "claude").chmod(0o755)
    (tmp_path / "reply.json").write_text(json.dumps({"result": json.dumps(reply), "num_turns": 1, "total_cost_usd": 0, "modelUsage": {}}))
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "CLAUDE_CODE_OAUTH_TOKEN"}
    env.update(PATH=f"{bin_}:{env['PATH']}", FAKE_REPLY=str(tmp_path / "reply.json"), **({"CLAUDE_CODE_OAUTH_TOKEN": "fake"} if token else {}))
    origin, work = tmp_path / "origin.git", tmp_path / "work"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work.mkdir()
    mini_repo(str(work), defect=True)
    (work / ".gitignore").write_text("__pycache__/\n")
    for f in ("tools/push.py", "hooks/pre-push", "pyproject.toml"):
        (work / f).parent.mkdir(exist_ok=True)
        shutil.copy(ROOT / f, work / f)
    shutil.copytree(ROOT / "ops", work / "ops", ignore=shutil.ignore_patterns("runs", "fixtures", "__pycache__"))
    for c in (["init", "-q", "-b", "main"], ["config", "user.name", "t"], ["config", "user.email", "t@t"], ["remote", "add", "origin", str(origin)], ["add", "-A"], ["commit", "-qm", "green"],
              ["push", "-q", "origin", "main"], ["config", "core.hooksPath", "hooks"]):
        assert git(work, *c, env=env).returncode == 0, c
    return work, origin, env


def push_red_test(work: pathlib.Path, env: dict[str, str], push: tuple[str, ...] = ("python3", "tools/push.py")) -> subprocess.CompletedProcess[str]:
    """Commit a failing test on top of the green commit, then push."""
    (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
    git(work, "commit", "-qam", "A test that fails", env=env)
    return subprocess.run(push, cwd=work, capture_output=True, text=True, env=env)


FIX_REPLY: dict[str, object] = {"reason": "The renderer added 1.", "properties": [], "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 3"}]}


def heads(origin: pathlib.Path) -> list[str]:
    return git(origin, "log", "--format=%s", "main").stdout.splitlines()


def test_push_green_goes_through() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        (work / "DOC.md").write_text("B.\n")
        git(work, "commit", "-qam", "Doc", env=env)
        r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
        assert r.returncode == 0 and heads(origin)[0] == "Doc", r.stderr


def test_push_red_is_fixed_and_the_fix_lands_on_top() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        r = push_red_test(work, env)
        log = heads(origin)
        assert r.returncode == 0 and len(log) == 3 and log[1] == "A test that fails" and log[0].startswith("Fix the failing test test_triple"), (r.stderr, log)
        assert git(origin, "rev-parse", "main").stdout == git(work, "rev-parse", "HEAD").stdout
        assert "FAIL test_triple" in git(origin, "log", "-1", "--format=%B", "main").stdout and not git(origin, "branch", "--list", "failed/*").stdout


def test_bare_push_of_a_red_main_is_refused() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env, push=("git", "push", "origin", "main"))
        assert r.returncode != 0 and git(origin, "rev-parse", "main").stdout == before and "push refused" in r.stderr
        assert git(work, "log", "-1", "--format=%s").stdout.startswith("Fix the failing test")        # the fix waits locally; the next push carries it
        assert git(work, "push", "origin", "main", env=env).returncode == 0 and len(heads(origin)) == 3


def test_two_failed_fixes_push_a_failed_branch_and_leave_main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        bad_edit = {"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}
        work, origin, env = sandbox(tmp, {**FIX_REPLY, "edits": [bad_edit]})
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env)
        branches = git(origin, "branch", "--list", "failed/*").stdout.split()
        assert r.returncode == 2 and len(branches) == 1 and re.fullmatch(r"failed/\d{4}-\d\d-\d\d-triple", branches[0]) and branches[0] in r.stdout.strip().splitlines()[-1], (r.stdout, r.stderr[-500:])
        assert git(origin, "rev-parse", "main").stdout == before
        log = git(origin, "log", "--format=%s", branches[0]).stdout.splitlines()
        assert log[-2] == "A test that fails"
        assert sum(s.startswith("Failed attempt to fix") for s in log) == 2 and "test_triple" in git(origin, "show", f"{branches[0]}:tools/test_tools.py").stdout


def test_a_failed_branch_is_resolved_when_its_test_is_on_main() -> None:
    """Pure: a branch is resolved when the first FAIL line of its message names a test of main; no FAIL line, never."""
    message = "Failed attempt to fix the failing test test_a\n\nFAIL test_a - boom\nFAIL test_b - boom\n"
    assert failing_test(message) == "test_a" and failing_test("A message\n") is None
    branches = tuple(Branch(name=f"failed/2026-12-19-{n}", test=failing_test(m)) for n, m in (("a", message), ("b", "FAIL test_b - x"), ("c", "no failure line")))
    assert [b.name for b in resolved(branches, frozenset({"test_a", "test_c"}))] == ["failed/2026-12-19-a"]


def test_tidy_deletes_a_failed_branch_only_once_its_test_is_on_main() -> None:
    """The code operation, woken with --tidy, lists the remote's failed/ branches and deletes the resolved ones, saying so in one line."""
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, {**FIX_REPLY, "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}]})
        assert push_red_test(work, env).returncode == 2
        branch = git(origin, "branch", "--list", "failed/*").stdout.split()[0]

        def tidy_now() -> subprocess.CompletedProcess[str]:
            return subprocess.run(["python3", "-m", "ops.code", "--tidy"], cwd=work, capture_output=True, text=True, env=env)
        r = tidy_now()
        assert r.returncode == 0 and r.stdout == "" and git(origin, "branch", "--list", "failed/*").stdout.split() == [branch], r.stderr      # test_triple is not on main yet
        git(work, "reset", "-q", "--hard", "origin/main", env=env)
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        (work / "tools" / "calc.py").write_text((work / "tools" / "calc.py").read_text().replace(" + 1", ""))
        git(work, "commit", "-qam", "The test with its fix", env=env)
        assert subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env).returncode == 0
        r = tidy_now()
        assert r.stdout == f"deleted {branch}: test_triple is a test on main\n" and not git(origin, "branch", "--list", "failed/*").stdout, (r.stdout, r.stderr)


def test_push_of_a_commit_that_skips_the_check_is_refused() -> None:
    for marker in ("[skip ci]", "[ci skip]", "[no ci]", "[skip actions]", "\n\nskip-checks: true"):
        with tempfile.TemporaryDirectory() as tmp:
            work, origin, env = sandbox(tmp, FIX_REPLY)
            before = git(origin, "rev-parse", "main").stdout
            (work / "DOC.md").write_text("B.\n")
            git(work, "add", "-A", env=env)
            git(work, "commit", "-qm", "Doc " + marker, env=env)
            r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
            assert r.returncode != 0 and git(origin, "rev-parse", "main").stdout == before and "skip the automatic check" in r.stderr, (marker, r.stderr)


def test_push_to_another_branch_is_not_checked() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        git(work, "checkout", "-qb", "feature", env=env)
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        git(work, "commit", "-qam", "red", env=env)
        assert git(work, "push", "origin", "feature", env=env).returncode == 0
        assert git(origin, "rev-parse", "feature").returncode == 0 and len(heads(origin)) == 1


def test_no_model_means_refusal_naming_the_tests() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY, token=False)
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env)
        assert r.returncode == 1 and "FAIL test_triple" in r.stderr and "No fix was attempted" in r.stderr
        assert git(origin, "rev-parse", "main").stdout == before and not git(origin, "branch", "--list", "failed/*").stdout


# ---- the loop, with a step of its own and a fake model ---------------------------------------------------------------------

class Num(Shape):
    n: int


class NumChecked(Shape):
    pass


def num_step(verify: Callable[[Num, None], Accepted[NumChecked] | Rejected], render: Callable[[Num, NumChecked, Meta], str]) -> Step[Num, None, NumChecked, str]:
    return Step("probe", "ops.audit", Settings(model="x"), wire_of(Num, Num(n=1)), NumChecked, verify, render)


def says(*replies: str) -> tuple[Model, list[str]]:
    queue, seen = list(replies), []

    def model(settings: Settings, text: str, cwd: str | None) -> Reply:
        seen.append(text)
        return Reply(queue.pop(0), 1, 0.0, ())
    return model, seen


def test_step_keeps_the_traceback_when_a_script_raises() -> None:
    """A KeyError in verify or render stops the step with a record that holds the traceback; a rejection is not an exception."""
    def boom_verify(out: Num, ctx: None) -> Accepted[NumChecked] | Rejected:
        raise KeyError("missing_field")

    def boom_render(out: Num, checked: NumChecked, meta: Meta) -> str:
        raise KeyError("missing_field")
    for step in (num_step(boom_verify, lambda o, c, m: ""), num_step(lambda o, c: Accepted(NumChecked()), boom_render)):
        model, _ = says('{"n": 1}')
        outcome = loop.run(step, None, "", model)
        assert isinstance(outcome, Failed) and "KeyError" in outcome.error and "missing_field" in (outcome.record.traceback or "") and len(outcome.record.attempts) == 1


def test_step_retries_once_when_verify_rejects() -> None:
    """A reply the check rejects is sent back once with the reason; a second rejection fails the step."""
    def verify(out: Num, ctx: None) -> Accepted[NumChecked] | Rejected:
        return Accepted(NumChecked()) if out.n == 2 else Rejected(f"the figure {out.n} is not in the results")
    step = num_step(verify, lambda o, c, m: "done")
    model, seen = says('{"n": 1}', '{"n": 2}')
    done = loop.run(step, None, "", model)
    assert isinstance(done, Done) and done.record.meta and done.record.meta.attempts == 2 and "the figure 1 is not in the results" in seen[1]
    model, _ = says('{"n": 1}', '{"n": 3}')
    failed = loop.run(step, None, "", model)
    assert isinstance(failed, Failed) and "the figure 3" in failed.error and failed.record.traceback is None


def test_step_reads_the_reply_as_its_type_and_says_what_is_wrong() -> None:
    step = num_step(lambda o, c: Accepted(NumChecked()), lambda o, c, m: "done")
    model, seen = says('{"n": "one"}', '{"n": 1, "x": 2}')
    outcome = loop.run(step, None, "", model)
    assert isinstance(outcome, Failed) and "`n`" in seen[1] and "`x`" in outcome.error and "Extra inputs" in outcome.error


def test_a_failed_model_call_is_a_failed_step_with_its_record() -> None:
    step = num_step(lambda o, c: Accepted(NumChecked()), lambda o, c, m: "done")
    outcome = loop.run(step, None, "", lambda s, t, cwd: CallFailed("no network"))
    assert isinstance(outcome, Failed) and "no network" in outcome.error and outcome.record.attempts == ()


def test_solve_scorer_reads_the_reply() -> None:
    task = NumberTask(id="wrong", prompt="p", number=NumberSpec(label="COUNT", min=0, max=10, truth=0.4))
    ctx = solve.SolveCtx(task)
    for reply, want in (('{"value": 3, "reason": "r"}', 3), ('{"value": 11, "reason": "r"}', None)):      # outside the range: no number
        value = solve.WIRE.read(reply)[0]
        assert value is not None
        v = solve.verify(value, ctx)
        assert isinstance(v, Accepted) and v.checked.score == score.NumberScore(value=want)
    assert solve.WIRE.read('{"value": true}')[0] is None and solve.WIRE.read('{"value": 4.5}')[0] is None


def test_replay_10_audit_md_regenerates_from_stored_json() -> None:
    records = [r for r in sorted((ROOT / "ops" / "audit" / "runs").glob("*/record.jsonl")) if "output" in json.loads(r.read_text().splitlines()[0])]
    if not records:
        print("skipped: no stored audit record yet")
        return
    rec = StepRecord.model_validate_json(records[-1].read_text().splitlines()[0])
    again = rerender(audit.STEP, rec).files[0].text
    assert again == (ROOT / "AUDIT.md").read_text(), "AUDIT.md differs from the one regenerated from the latest stored record"


def test_stored_records_fit_the_record_shape() -> None:
    n = 0
    for p in sorted((ROOT / "ops").glob("*/runs/*/record.jsonl")) + sorted((ROOT / "ops").glob("*/*/runs/*/record.jsonl")):
        StepRecord.model_validate_json(p.read_text().splitlines()[0])
        n += 1
    assert n >= 9


def tests() -> Iterator[tuple[str, Callable[[], None]]]:
    names = sorted(n for n, f in globals().items() if n.startswith("test_") and callable(f))
    for n in ["test_mypy_strict"] + [x for x in names if x != "test_mypy_strict"]:
        yield n, globals()[n]


if __name__ == "__main__":
    failed = 0
    for name, fn in tests():
        try:
            fn()
            print("ok  ", name)
        except Exception as e:
            failed += 1
            print("FAIL", name, "-", e)
    sys.exit(1 if failed else 0)
