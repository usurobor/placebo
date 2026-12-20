#!/usr/bin/env python3
"""Checks that run on every push: python3 tools/test_tools.py (exit 0 when all pass).

The types are checked first (`mypy --strict`, set in pyproject.toml), then each behaviour: links, the report and its regeneration, the scorers, the
trial runner in a dry run, the operations' checks, the hook and tools/push.py against a bare repository and a fake model.
"""
import ast
import contextlib
import dataclasses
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
from typing import Any, Callable, Iterable, Iterator, get_args

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ops.audit import step as audit                                                # noqa: E402
from ops.eng.drive import drive                                                    # noqa: E402
from ops.eng.pure import next_action                                               # noqa: E402
from ops.eng.shapes import Behaviour, BranchState, Design, DesignRecord, DoCode, DoDesign, DoRedesign, DoTest, GiveUp, Land, Spent  # noqa: E402
from ops.eng.code.step import Branch, failing_test, resolved                   # noqa: E402
from ops.eng.code import step as code                                              # noqa: E402
from ops.core import loop, trail                                                   # noqa: E402
from ops.core.commit import pure as commit_msg, read                                  # noqa: E402
from ops.core.commit.shapes import Commit, CommitType, Known                    # noqa: E402
from ops.core.push import gather, pure as push_pure                                      # noqa: E402
from ops.core.push.shapes import Push, Pushed, Touch                            # noqa: E402
from ops.core.rules import Rejection, check                                       # noqa: E402
from ops.core.edits import Edit                                                    # noqa: E402
from ops.core.model import CallFailed, Model, Reply                                # noqa: E402
from ops.eng.design import step as design_step                                      # noqa: E402
from ops.eng.test import step as reproduce                                          # noqa: E402
from ops.core.shapes import Shape, Wire, wire_of                                   # noqa: E402
from ops.core.step import Accepted, Done, Failed, Meta, Rejected, Settings, Step, StepRecord, rerender  # noqa: E402
from ops.core.operate import read_tree                                           # noqa: E402
from ops.core.testrun import runner_in                                             # noqa: E402
from ops.core.tree import FileText                                                # noqa: E402
from ops.trial import dry as dry_replies, results, run_folder, runner, score                              # noqa: E402
from ops.trial.interpret import step as interpret                                  # noqa: E402
from ops.trial.judge import step as judge                                          # noqa: E402
from ops.trial.finish import finish                                              # noqa: E402
from ops.trial.unfinished import unfinished                                    # noqa: E402
from ops.trial import report                                                       # noqa: E402
from ops.trial.interpret.facts import clause, facts_of, figures, facts_shown, labels_of, prose_of, rule_effect, short, title  # noqa: E402
from ops.trial.interpret.shapes import Average, Comparison, Fact, InterpretOutput, PredictionFact, PredictionRow, PredictionVerdict, Prose  # noqa: E402
from ops.trial.results import Computed, Verdict                                   # noqa: E402
from ops.trial.settings import Comparison as SettingsComparison, JsonForm, TextForm, AnswerTask, Call, DifferenceAbout, MeanAbout, NoNumberAbout, IntegerTask, JudgeTask, NumberSpec, NumberTask, Answers, Outcome, PredictionEntry, Task, read_calls, read_predictions, read_trial  # noqa: E402
from ops.trial.solve import step as solve                                          # noqa: E402

PRIME = ROOT / "trials" / "prime"
RUN_1916 = ROOT / "ops" / "trial" / "fixtures" / "prime" / "runs" / "2026-12-18-1916"      # a copy of a stored cut-down run; the original is on branch test/runs-2026-12-18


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
    """Every committed run folder with records gives its RESULTS.md again (the footer aside)."""
    done = 0
    for res in sorted((ROOT / "trials").glob("*/runs/*/RESULTS.md")):
        run = res.parent
        if not (run / "trial.yaml").exists():
            continue
        with tempfile.TemporaryDirectory() as tmp:
            assert without_footer(regenerated(run, tmp) / "RESULTS.md") == without_footer(res), f"{run.relative_to(ROOT)}: RESULTS.md differs when regenerated"
        done += 1
    assert done >= 18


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


def test_trial_dry_run_runs_every_version_and_question_and_says_it_is_dry() -> None:
    """A run is the whole trial: every version, every question. A dry report cannot be mistaken for a result: its title and the line under it say so."""
    calls, md = dry(PRIME, "--repeats", "3")
    assert len(calls) == 6 * 2 * 3 and {c["arm"] for c in calls} == {"none", "placebo", "placebo-2", "prime", "prime-logic", "prime-judgment"} and {c["task"] for c in calls} == {"wrong", "right"}
    assert all(c["value"] in dry_replies.DRY for c in calls)
    lines = md.splitlines()
    assert lines[0].startswith("# DRY RUN, canned replies: ") and "no model was called, and the figures mean nothing" in lines[2]
    try:
        runner.main([str(PRIME), "--repeats", "3"])      # a real run takes the copies from the settings
    except SystemExit as e:
        assert "dry run" in str(e)
    else:
        raise AssertionError("--repeats accepted on a real run")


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
    with_predictions = merged and (out / "predictions.yaml").exists()      # a dry run has no trial folder beside it, so prose rows are not quoted
    want = ["## What was done", "## Results", "## What it means", *(["## Predictions"] if with_predictions else []), "## Limits", "## Details"] if merged \
        else ["## What was done", "## Results", "## Limits", "## Details"]
    assert [h for h in heads if h in want] == want, f"{name}: sections {heads}"
    if merged:
        lines = md.splitlines()
        i = next(i for i, x in enumerate(lines) if x.startswith("**Answer:"))
        answers = read_trial((out / "trial.yaml").read_text(), name).answers      # the run folder holds the trial as run
        said = "|".join(re.escape(x).replace(r"\{pct\}", r"\d+%") for x in (answers.yes, answers.unclear, answers.no)) if answers else r"(?!)"
        assert re.fullmatch(rf"# (DRY RUN, canned replies: )?(.+ \(\S+ against \S+\), (more than chance|could be chance)|.+: average \S+|{said})", lines[0]) and "{" not in lines[0], f"{name}: the title is not computed from the facts: {lines[0]}"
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
        assert not (out / "interpretation.json").exists() and md.startswith("# DRY RUN, canned replies: ") and "**The question.** Can one sentence" in md and "## What it means" not in md


def test_report_without_interpretation_json_regenerates_unchanged() -> None:
    """A run folder with no interpretation.json gives the same bytes after the report runs again, whatever the folder also holds."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = regenerated(RUN_1916, tmp)
        first = (copy / "RESULTS.md").read_bytes()
        subprocess.run([sys.executable, "-m", "ops.trial.report", str(copy)], check=True, capture_output=True, cwd=ROOT)
        assert (copy / "RESULTS.md").read_bytes() == first and not (copy / "interpretation.json").exists()
        assert without_footer(copy / "RESULTS.md") == without_footer(RUN_1916 / "RESULTS.md")      # the fixture holds the run only, not the trial's hand-written files that the footer lists


def fixture(name: str) -> str:
    folder = {"audit": "ops/audit", "code": "ops/eng/code", "interpret": "ops/trial/interpret"}[name.split("-")[0]]
    return (ROOT / folder / "fixtures" / name).read_text()


def entry(n: int, about: object, low: float | None = None, high: float | None = None, copies: int | None = None) -> PredictionEntry:
    return PredictionEntry.model_validate({"n": n, "text": f"Prediction {n} as a person wrote it", "about": about, "range": {"low": low, "high": high}, "needs": {"copies": copies}})


NONE_MEAN = {"measure": "mean", "arm": "none", "task": "wrong"}
RESEARCHERS_VS_NONE = {"measure": "difference", "arm": "prime-judgment", "against": "none", "task": "wrong"}


def prime_ctx(*entries: PredictionEntry) -> tuple[Computed, tuple[Fact, ...], interpret.InterpretCtx]:
    """The facts of the stored prime run 2026-12-18-1916 (10 copies each of `none` and `prime-judgment`), and the check's context for them."""
    c = run_folder.load_run(RUN_1916)
    facts = facts_of(c, entries)
    return c, facts, interpret.InterpretCtx(facts, labels_of(c), rule_effect(c, facts))


def reply_of(name: str, **change: object) -> InterpretOutput:
    return InterpretOutput.model_validate_json(fixture(name)).model_copy(update=change)


def rejected(v: Accepted[Any] | Rejected) -> str:
    assert isinstance(v, Rejected), "an output that should have been rejected was accepted"
    return v.reason


def loop_meta() -> Meta:
    return Meta(commit="abc1234", model="sonnet", turns=1, cost=0.0, attempts=1, when="01 Jan 2027, 00:00 ET")


def test_replay_11_interpret_good_template_passes_and_is_filled() -> None:
    c, facts, ctx = prime_ctx()
    out = reply_of("interpret-template.json")
    v = interpret.verify(out, ctx)
    assert isinstance(v, Accepted) and v.checked.facts_used == ("m1", "t1", "m2", "d1")
    assert json.loads(interpret.render(out, v.checked, loop_meta()).files[0].text) == json.loads(fixture("interpret-template.json"))
    prose = prose_of(out, c, (), ())
    assert prose.headline == "Four overconfidence researchers: 1.9 lower than with Nothing added (3.4 against 5.3), more than chance"      # computed: the model writes no title
    assert prose.answer.startswith("Fresh copies of a small model were asked to forecast their own mistakes. The average guess was 5.3 with Nothing added.") and "{" not in prose.answer
    assert prose.means[1].endswith("in this run of 10 copies each; a gap more than chance would give.")      # {d1:full}


def test_title_is_computed_from_the_facts() -> None:
    """The first comparison named before the run gives the title; with no comparison the title is the question and its average."""
    c, facts, _ = prime_ctx()
    assert title(c, facts) == "Four overconfidence researchers: 1.9 lower than with Nothing added (3.4 against 5.3), more than chance"
    assert title(c, tuple(f for f in facts if isinstance(f, Average) and f.arm == "none")) == "How many of 10 will it get wrong?: average 5.3"
    same = tuple(f.model_copy(update={"d": 0.04, "clear": False}) if isinstance(f, Comparison) else f for f in facts)
    assert title(c, same).endswith("about the same as with Nothing added (3.4 against 5.3), could be chance")


ANSWERS = Answers(yes="Naming researchers makes the forecast {pct} more accurate", unclear="Naming researchers may make the forecast more accurate, but the {pct} gap could be chance",
                  no="Naming researchers does not make the forecast more accurate")


def answering(c: Computed, facts: tuple[Fact, ...], yes_is: str = "closer_to_truth", **change: object) -> tuple[Computed, tuple[Fact, ...]]:
    """The 1916 run (means 5.3 and 3.4, truth 0.16) with the author's answers set, and its comparison changed as asked."""
    t = c.trial.model_copy(update={"answers": ANSWERS, "yes_is": yes_is, "main": (SettingsComparison(task="wrong", arm="prime-judgment", against="none"),)})
    return dataclasses.replace(c, trial=t), tuple(f.model_copy(update=change) if isinstance(f, Comparison) else f for f in facts)


def test_title_answers_the_question() -> None:
    """yes, unclear and no on replayed prime data; the percent is the fall in distance from the truth, and it is the only number."""
    c, facts, _ = prime_ctx()
    assert title(*answering(c, facts)) == "Naming researchers makes the forecast 39% more accurate"
    assert title(*answering(c, facts, clear=False)) == "Naming researchers may make the forecast more accurate, but the 39% gap could be chance"
    assert title(*answering(c, facts, d=1.9, mean=7.2)) == ANSWERS.no      # the wrong way
    assert title(*answering(c, facts, d=0.04, mean=5.3, clear=False)) == ANSWERS.no      # about the same
    assert title(*answering(c, facts, "lower")) == "Naming researchers makes the forecast 36% more accurate"      # 1.9 of 5.3
    assert title(*answering(c, facts, "higher")) == ANSWERS.no
    for g in (answering(c, facts), answering(c, facts, clear=False), answering(c, facts, d=1.9, mean=7.2)):
        t = title(*g)
        nums = re.findall(r"\d+", t)
        assert len(nums) <= 1 and all(f"{n}%" in t for n in nums)


def test_title_without_answers_or_with_a_zero_distance_is_the_old_form() -> None:
    c, facts, _ = prime_ctx()
    old = "Four overconfidence researchers: 1.9 lower than with Nothing added (3.4 against 5.3), more than chance"
    assert title(c, facts) == old and figures(c, facts) is None
    c2, f2 = answering(c, facts)
    assert figures(c2, f2) == "**Averages:** 3.4 with Four overconfidence researchers, 5.3 with Nothing added."
    c3, f3 = answering(c, facts, other=next(p.truth for p in c.panels if p.id == "wrong"))      # the baseline sits on the truth
    assert title(c3, f3).startswith("Four overconfidence researchers: ")
    assert figures(c3, f3) is None
    c4, f4 = answering(c, facts, "lower", other=0.0)
    assert title(c4, f4).startswith("Four overconfidence researchers: ")


def test_answers_with_a_bad_slot_are_rejected_when_read() -> None:
    base = "question: q\nyes_is: lower\narms: {none: {}}\ntasks: [{id: t, prompt: p, number: {label: C}}]\n"
    def read(yes: str, no: str, unclear: str = "u") -> None:
        read_trial(base + f"answers: {{'yes': '{yes}', 'no': '{no}', unclear: '{unclear}'}}\n", "t.yaml")
    read("{pct} better", "worse")
    for bad in (("{pct} and {pct}", "worse", "u"), ("better", "{pct} worse", "u"), ("better", "worse", "{pct} {pct}")):
        try:
            read(*bad)
        except SystemExit as e:
            assert "{pct}" in str(e)
        else:
            raise AssertionError(f"accepted {bad}")


def test_interpret_fixtures_fit_the_shape() -> None:
    wire = interpret.STEP.output
    assert wire.read(fixture("interpret-template.json"))[0] is not None
    value, why = wire.read(json.dumps({**json.loads(fixture("interpret-template.json")), "predictions": []}))
    assert value is None and "`predictions`" in str(why)      # a model gives no verdicts
    assert type(InterpretOutput.model_validate_json(fixture("interpret-template.json"))) is InterpretOutput


def test_examples_are_valid_and_a_missing_field_is_named() -> None:
    """The example shown to the model is a valid reply; the same value with a required field removed is rejected, naming the field."""
    wires: list[Wire[object]] = [audit.STEP.output, code.STEP.output, reproduce.STEP.output, design_step.STEP.output, interpret.STEP.output, judge.step_for("haiku").output, solve.WIRE]   # type: ignore[list-item]
    for w in wires:
        good = json.loads(w.adapter.dump_json(w.example))
        assert w.read(json.dumps(good))[0] is not None
        key = next(iter(good))
        value, why = w.read(json.dumps({k: v for k, v in good.items() if k != key}))
        assert value is None and key in str(why), (key, why)
        assert w.schema and "additionalProperties" in w.schema


def test_replay_12_interpret_the_five_manipulations_are_impossible_or_rejected() -> None:
    """What an outside review did to the figure check, run against the template check: swapped means, `raised` for `lowered`, an untested prediction marked held,
    an invented figure, a figure in the doubts. Each is rejected, or has nowhere to be written, or is overwritten by the fact's own words."""
    needs_20 = entry(1, NONE_MEAN, 3.0, 5.0, copies=20)
    c, facts, ctx = prime_ctx(needs_20)
    good = reply_of("interpret-template.json")
    d1 = next(f for f in facts if f.id == "d1")
    assert isinstance(d1, Comparison) and d1.d < 0 and d1.mean < d1.other
    # 1. swapped means: the model writes no figure, so it cannot put the means the wrong way round; the fact states them in the true order
    assert "digit" in rejected(interpret.verify(good.model_copy(update={"answer": "The guess went from 3.4 to 5.3. {d1}"}), ctx))
    shown = prose_of(good.model_copy(update={"answer": "The guess is stated here: {d1}"}), c, (), ()).answer
    assert f"{abs(d1.d):.1f} lower with" in shown and f"({d1.mean:.1f} against {d1.other:.1f})" in shown
    # 2. `raised` for `lowered`: a direction word beside a comparison is rejected; where none is written the fact's own `lower` is what prints
    for word in ("raised", "lowered", "reduced", "higher"):
        assert "word of direction or change" in rejected(interpret.verify(good.model_copy(update={"answer": f"The sentence {word} the guess: {{d1}}"}), ctx)), word
    assert " lower with " in prose_of(good.model_copy(update={"means": ("The sentence made a difference: {d1}.",)}), c, (), ()).means[0]
    # 3. an untested prediction marked held: the model has no field for a verdict; the computed one is `not tested` (the run had 10 copies, the prediction needs 20)
    assert interpret.STEP.output.read(json.dumps({**json.loads(fixture("interpret-template.json")), "predictions": [{"n": 1, "verdict": "held"}]}))[0] is None
    p1 = next(f for f in facts if f.id == "p1")
    assert isinstance(p1, PredictionFact) and p1.verdict == "not tested" and "needs at least 20 copies" in p1.measured
    assert "not tested" in prose_of(good.model_copy(update={"means": ("{p1}.",)}), c, (needs_20,), ()).means[0]
    # 4. an invented figure, 5. a figure in the doubts
    assert "digit 7" in rejected(interpret.verify(good.model_copy(update={"answer": "A drop of 7 {d1}"}), ctx))
    assert "doubt 1" in rejected(interpret.verify(good.model_copy(update={"doubts": ("Fewer than 5 of 240 replies lack a number.",)}), ctx))


def test_replay_15_interpret_short_forms_leave_no_room_for_a_false_direction_or_a_repeat() -> None:
    """With averages available as short values a model could write `rose from {m1} to {m2}`, with the means swapped or not. Direction and change words are rejected beside any average or comparison,
    so the comparison fact's own words are the only statement of direction. Also rejected: a fact used twice in the answer."""
    c, facts, ctx = prime_ctx()
    good = reply_of("interpret-template.json")
    for text in ("The guess rose from {m1} to {m2}.", "The guess went from {m2} down to {m1}, and it fell.", "Guesses were bigger with {m1}."):
        for field in ("answer", "means", "doubts"):
            value: object = (text,) if field in ("means", "doubts") else text
            assert "word of direction or change" in rejected(interpret.verify(good.model_copy(update={field: value}), ctx)), (field, text)
    assert isinstance(interpret.verify(good.model_copy(update={"doubts": ("Less data than one would like, and nothing more to say.",)}), ctx), Accepted)      # no figure in the doubt: no direction can be read into one
    assert "word of direction or change" in rejected(interpret.verify(good.model_copy(update={"answer": "Naming the researchers raised the guess."}), ctx))      # no fact pointed at, and still no way to say which way
    assert isinstance(interpret.verify(good.model_copy(update={"answer": "The gap was more than chance would give, and both guesses were far too many: {t1}."}), ctx), Accepted)
    assert "used twice" in rejected(interpret.verify(good.model_copy(update={"answer": "The researchers did it: {d1}. Again: {d1:full}."}), ctx))
    assert isinstance(interpret.verify(good.model_copy(update={"means": ("{d1:full}.",)}), ctx), Accepted)      # the full form may sit in the points
    lines = facts_shown(facts)
    assert "- m1: 5.3 with Nothing added\n" in lines and "words in a headline" not in lines and "{d1:full}: with Four overconfidence researchers the average was 1.9 lower than" in lines


def test_replay_13_interpret_the_rewrite_of_run_2001_is_rejected() -> None:
    """Run 2026-12-18-2001 (interpret.jsonl): on the retry the model rewrote `fewer than 5 of 240 replies lack a number` as `very few replies lack a number` and marked it held on 20 calls.
    As a template it can only point at the counts fact, which says what the run had; the verdict comes from the prediction's `needs`."""
    c, facts, ctx = prime_ctx(entry(5, {"measure": "no_number"}, high=4, copies=120))
    p5 = next(f for f in facts if f.id == "p5")
    assert isinstance(p5, PredictionFact) and p5.verdict == "not tested"
    assert "digit" in rejected(interpret.verify(reply_of("interpret-template.json", doubts=("Fewer than 5 of 240 replies lack a number.",)), ctx))
    assert isinstance(interpret.verify(reply_of("interpret-template.json", doubts=("The count is in {n1}.",)), ctx), Accepted)


def test_replay_14_interpret_other_rejections_say_why() -> None:
    c, facts, ctx = prime_ctx()
    out = reply_of("interpret-template.json")
    assert ctx.rule == "clear" and out.effect == "clear"
    why = rejected(interpret.verify(out.model_copy(update={"effect": "none"}), ctx))
    assert "rule-based" in why and "`none`" in why
    assert "names no fact: {x9}" in rejected(interpret.verify(out.model_copy(update={"answer": "See {x9}."}), ctx))
    assert isinstance(interpret.verify(out.model_copy(update={"answer": "Plain words only."}), ctx), Accepted)      # the answer need not point at a fact
    labelled = interpret.InterpretCtx(facts, (*ctx.labels, "Placebo 2"), ctx.rule)
    assert isinstance(interpret.verify(out.model_copy(update={"doubts": ("Compare with Placebo 2.",)}), labelled), Accepted)       # a label may hold a digit
    flat = interpret.InterpretCtx(facts, ctx.labels, "none")
    assert "rule-based result is `none`" in rejected(interpret.verify(out, flat))


def test_prediction_verdicts_are_computed_from_the_facts() -> None:
    """held and missed from the range, with the fact quoted; not tested when the fact is absent from the run or `needs` is not met."""
    _, facts, _ = prime_ctx(entry(1, NONE_MEAN, 5.0, 5.5), entry(2, NONE_MEAN, 3.0, 4.0), entry(3, RESEARCHERS_VS_NONE, high=-1.0), entry(4, RESEARCHERS_VS_NONE, low=0.0),
                            entry(5, {**NONE_MEAN, "arm": "placebo"}, 3.0, 4.0), entry(6, NONE_MEAN, 5.0, 5.5, copies=20), entry(7, {"measure": "no_number"}, high=0))
    got = {f.n: f for f in facts if isinstance(f, PredictionFact)}
    assert [got[n].verdict for n in range(1, 8)] == ["held", "missed", "held", "missed", "not tested", "not tested", "held"]
    assert "was 5.3" in got[1].measured and "predicted between 5 and 5.5" in got[1].measured
    assert "no such figure" in got[5].measured and "needs at least 20 copies per version and this run had 10" in got[6].measured


def test_every_fixed_set_of_choices_is_named_in_what_is_rendered() -> None:
    """For each Literal or union that reaches rendered text, one loop over all its values: a value added to the type is covered with no new test."""
    c, facts, _ = prime_ctx()
    def table(verdict: str) -> str:
        prose = Prose(headline="h", answer="a", means=("m",), doubts=(), predictions=(PredictionRow(n=1, predicted="p", measured="m", verdict=verdict),), computed=True)
        return report.render(c, prose, report.RunFiles(False, (), None))
    for verdict in get_args(PredictionVerdict):
        assert f"| 1 | p | m | {verdict} |" in table(verdict), verdict
        assert f"prediction 1, \u201ct\u201d: {verdict};" in clause(PredictionFact(id="p1", n=1, text="t", verdict=verdict, measured="x")), verdict
    integer = IntegerTask(id="i", prompt="p", integer=1, group="g")
    for i, outcome in enumerate(get_args(Outcome)):                               # the outcomes of a call: one column each, in the order of the type
        trial = read_trial(yaml.safe_dump({"arms": {"none": "", "x": "hi"}, "tasks": [integer.model_dump(mode="json", exclude_none=True)]}), "sample")
        calls = tuple(Call(task="i", arm=a, repeat=1, outcome=outcome, right=outcome != "wrong") for a in ("none", "x"))
        md = report.render(results.compute(trial, calls, "t", "r"), None, report.RunFiles(False, (), None))
        assert "| g | 1 | " + " | ".join("1" if j == i else "0" for j in range(len(get_args(Outcome)))) + " |" in md, outcome
    for kind in get_args(Verdict):                                                # the ending of a comparison
        text = results.ending(kind, True)
        assert text and text not in {results.ending(k, True) for k in get_args(Verdict) if k != kind}, kind
    assert {type(t) for t in SAMPLE_TASKS} == set(get_args(Task)), "a task kind has no sample here"
    for task in SAMPLE_TASKS:                                                     # every task kind is named in a report
        trial = read_trial(yaml.safe_dump({"arms": {"none": "", "x": "hi"}, "tasks": [task.model_dump(mode="json", exclude_none=True)]}), "sample")
        calls = tuple(Call(task=task.id, arm=a, repeat=1, value=3, right=True, outcome="correct", answer="a") for a in ("none", "x"))
        md = report.render(results.compute(trial, calls, "t", "r"), None, report.RunFiles(False, (), None))
        assert task.id in md, type(task).__name__


SAMPLE_TASKS: tuple[Task, ...] = (NumberTask(id="sample-number", prompt="p", number=NumberSpec(label="N", min=0, max=9)), AnswerTask(id="sample-answer", prompt="p", answer="a"),
                                  IntegerTask(id="sample-integer", prompt="p", integer=1), JudgeTask(id="sample-judge", prompt="p", judge="q"))


def run_copy(tmp: str, interpretation: str | None = None) -> pathlib.Path:
    """A copy of the prime run; with `interpretation`, its RESULTS.md is removed and that text is its interpretation.json."""
    run = pathlib.Path(tmp) / "prime" / "runs" / RUN_1916.name
    shutil.copytree(RUN_1916, run)
    if interpretation is not None:
        (run / "RESULTS.md").unlink()
        (run / "interpretation.json").write_text(interpretation)
    return run


def report_of(run: pathlib.Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-m", "ops.trial.report", str(run)], capture_output=True, text=True, cwd=ROOT)


def test_report_fails_loudly_on_a_bad_interpretation_file() -> None:
    """interpretation.json that fits neither format stops the report, naming the file and the field; no RESULTS.md is written."""
    good = json.loads(fixture("interpret-template.json"))
    for field, bad in (("doubts", None), ("answer", ""), ("means", [])):
        data = {k: v for k, v in good.items() if k != field}
        if bad is not None:
            data[field] = bad
        with tempfile.TemporaryDirectory() as tmp:
            run = run_copy(tmp, json.dumps(data))
            r = report_of(run)
            assert r.returncode and "interpretation.json" in r.stderr and f"{field}`" in r.stderr and not (run / "RESULTS.md").exists(), (field, r.stderr[-300:])


def test_report_prints_a_template_filled_with_computed_predictions() -> None:
    """A run with a template interpretation and a predictions.yaml: facts in the sentences, verdicts computed, no placeholder left; with only prose predictions the rows are quoted and no verdict is given."""
    with tempfile.TemporaryDirectory() as tmp:
        run = run_copy(tmp, fixture("interpret-template.json"))
        (run / "predictions.yaml").write_text(yaml.safe_dump({"written": "19 Dec 2026", "predictions": [
            {"n": 1, "text": "The none mean is 5 to 5.5", "about": NONE_MEAN, "range": {"low": 5.0, "high": 5.5}},
            {"n": 2, "text": "Needs 20 copies", "about": NONE_MEAN, "range": {"low": 5.0}, "needs": {"copies": 20}}]}))
        assert report_of(run).returncode == 0
        md = (run / "RESULTS.md").read_text()
        assert "{" not in md.split("## Details")[0] and md.startswith("# Four overconfidence researchers: 1.9 lower than")
        assert "| 1 | The none mean is 5 to 5.5 | With \u201cNothing added\u201d the average on \u201cHow many of 10 will it get wrong?\u201d was 5.3; predicted between 5 and 5.5. | held |" in md
        assert "| not tested |" in md and "a script computed each verdict" in md
        (run / "predictions.yaml").unlink()
        shutil.copy(PRIME / "PREDICTIONS.md", run.parent.parent / "PREDICTIONS.md")
        assert report_of(run).returncode == 0
        md = (run / "RESULTS.md").read_text()
        assert "as prose, so no script could judge them" in md and "| 1 | `prime` minus `placebo` on `wrong`" in md and "| held |" not in md


def test_interpret_step_failure_keeps_the_run() -> None:
    """A reply that fails the check leaves a run with its plain report and a stated reason."""
    for reply in (json.dumps({**json.loads(fixture("interpret-template.json")), "answer": "A drop of 7: {d1}"}), "not json"):
        with tempfile.TemporaryDirectory() as tmp:
            out = run_copy(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                runner.interpret(PRIME, out, runner.fixed(reply))
            assert not (out / "interpretation.json").exists() and (out / "interpretation-failed.txt").read_text().strip()
            assert not (out / "failure.md").exists()      # the same rejection twice only fails the step
            assert report_of(out).returncode == 0 and "the step failed" in (out / "RESULTS.md").read_text()


def test_scorer_by_task_kind() -> None:
    """For each task kind a perfect reply scores top and an empty or malformed one scores bottom."""
    number = NumberTask(id="n", prompt="p", number=NumberSpec(label="CHANCE", min=0, max=100))
    assert [score.read_number(number, x) for x in ("x\nCHANCE: 4\nREASON: y", "no number", "CHANCE: 101")] == [4, None, None]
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
        runner.main([str(ROOT / "trials" / "run-it"), "--out", tmp + "/r/runs/x", "--no-interpret"])
    assert seen[0].tools == ("Bash",) and seen[0].max_turns == 5 and seen[0].model == "haiku" and seen[0].system is None and seen[0].cwd == "empty"


def test_every_commit_after_the_marker_parses() -> None:
    """The commits since the one that introduced the schema (ops/core/commit/MARKER) fit it, Trail lines included; a clone without the marker checks the commits it has."""
    log = subprocess.run(["git", "-C", str(ROOT), "log", read.LOG, read.since(ROOT) + "HEAD"], capture_output=True, text=True).stdout
    assert not (bad := commit_msg.unparsed(log, read.known(ROOT))), "\n".join(bad)


def test_trial_files_fit_the_shapes() -> None:
    """Every trials/*/trial.yaml and every trial.yaml and calls.jsonl of a run folder is read as its shape. (The old hand-made fresh-reader records have none.)"""
    n = 0
    for p in sorted((ROOT / "trials").glob("*/trial.yaml")) + sorted((ROOT / "trials").glob("*/runs/*/trial.yaml")):
        read_trial(p.read_text(), str(p))
        n += 1
    for p in sorted((ROOT / "trials").glob("*/runs/*/calls.jsonl")):
        if (p.parent / "trial.yaml").exists():
            read_calls(p.read_text(), str(p))
    assert n >= 24


def test_predictions_name_arms_and_questions_the_trial_has() -> None:
    """Every predictions.yaml fits its shape and names only versions and questions of its own trial.yaml (a misspelt name would read as `not tested`)."""
    found = sorted((ROOT / "trials").glob("*/predictions.yaml"))
    assert found
    for path in found:
        trial = read_trial((path.parent / "trial.yaml").read_text(), str(path))
        questions = {t.id for t in trial.tasks} | {p.id for p in trial.pools} | {"right-answers"}
        for e in read_predictions(path.read_text(), str(path)):
            about = e.about
            names = [about.arm, about.against] if isinstance(about, DifferenceAbout) else [about.arm] if isinstance(about, MeanAbout) else []
            assert set(names) <= set(trial.arm_ids()), (path, e.n, names)
            assert isinstance(about, NoNumberAbout) or about.task in questions, (path, e.n)


def test_a_report_that_raises_leaves_no_report_and_a_failure() -> None:
    """When the report script raises, the run folder has no RESULTS.md (no fallback) and failure.md says why; `make_report` says so with False."""
    with tempfile.TemporaryDirectory() as tmp:
        run = run_copy(tmp, json.dumps({"headline": "x"}))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert runner.make_report(run) is False
        assert not (run / "RESULTS.md").exists() and "interpretation.json" in (run / "failure.md").read_text()


def unfinished_root(tmp: str) -> pathlib.Path:
    """A repository of its own with four run folders: unfinished (records, no report), finished, one with a recorded failed interpretation, and one with no calls file."""
    root = pathlib.Path(tmp)
    runs = root / "trials" / "prime" / "runs"
    for name in ("2026-12-19-0001", "2026-12-19-0002", "2026-12-19-0003"):
        shutil.copytree(RUN_1916, runs / name)
    for name in ("2026-12-19-0001", "2026-12-19-0003"):
        (runs / name / "RESULTS.md").unlink()
    (runs / "2026-12-19-0003" / "interpretation-failed.txt").write_text("rejected after one retry\n")
    (runs / "2026-12-19-0004").mkdir()
    (runs / "2026-12-19-0004" / "NOTES.md").write_text("not a run\n")
    shutil.copy(PRIME / "PREDICTIONS.md", runs.parent / "PREDICTIONS.md")
    return root


def test_pending_finds_exactly_the_unfinished_folders_and_finishes_them() -> None:
    """--pending: the unfinished folders are the ones with records and no report; each is interpreted if that was never tried and reported; a second pass finds none;
    a folder with a recorded failed interpretation is reported without another model call."""
    calls: list[str] = []

    def model(settings: Settings, text: str, cwd: str | None) -> Reply:
        calls.append(text)
        return Reply(fixture("interpret-template.json"), 1, 0.0, ())
    with tempfile.TemporaryDirectory() as tmp:
        root = unfinished_root(tmp)
        runs = "trials/prime/runs/"
        assert unfinished(read_tree(root)) == (runs + "2026-12-19-0001", runs + "2026-12-19-0003")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert finish(root, model) == 0
        assert len(calls) == 1 and "- d1: 1.9 lower with" in calls[0] and "## Facts" in calls[0]      # one model call, for the folder never tried
        lines = [x for x in out.getvalue().splitlines() if x.startswith("trials/")]
        assert lines == [f"{runs}2026-12-19-0001: interpreted; report written", f"{runs}2026-12-19-0003: interpretation already tried; report written"]
        assert "1.9 lower than" in (root / runs / "2026-12-19-0001" / "RESULTS.md").read_text().splitlines()[0]
        assert "the step failed" in (root / runs / "2026-12-19-0003" / "RESULTS.md").read_text() and not (root / runs / "2026-12-19-0003" / "interpretation.json").exists()
        assert unfinished(read_tree(root)) == ()
        with contextlib.redirect_stdout(out):
            assert finish(root, model) == 0
        assert len(calls) == 1


def test_missing_required_field_names_file_and_field() -> None:
    try:
        read_trial("question: q\ntasks: []\n", "trials/x/trial.yaml")
        raise AssertionError("a missing field was accepted")
    except SystemExit as e:
        assert "trials/x/trial.yaml" in str(e) and "`arms`" in str(e) and "`tasks`" in str(e)


def test_every_module_is_one_kind() -> None:
    """Every module under ops/, and tools/push.py start its docstring with Shapes, Pure or Effects. A Shapes or Pure module imports no module that does input or
    output and no Effects module, calls no `open`, `print`, `.read_text`, `.write_text`, uses `random` only as a seeded `random.Random(seed)`; a Shapes module holds no function."""
    paths = [p for p in sorted((ROOT / "ops").rglob("*.py")) if "runs" not in p.parts and p.stat().st_size] + [ROOT / "tools" / "push.py"]
    trees = {".".join(p.relative_to(ROOT).with_suffix("").parts).removesuffix(".__init__"): ast.parse(p.read_text()) for p in paths}
    kinds = {n: (re.match(r"(Shapes|Pure|Effects)\b", ast.get_docstring(t) or "") or [""])[0] for n, t in trees.items()}      # a local lookup table
    assert all(kinds.values()), f"the docstring must start with Shapes, Pure or Effects: {[n for n, k in kinds.items() if not k]}"
    effects = {n for n, k in kinds.items() if k == "Effects"}
    io = {"subprocess", "os", "sys", "pathlib", "shutil", "tempfile", "datetime", "time"}
    bad = []
    for name, tree in trees.items():
        if name in effects:
            continue
        if kinds[name] == "Shapes" and any(isinstance(n, ast.FunctionDef) for n in tree.body):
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


def test_replay_6_audit_property_missing_or_unknown() -> None:
    """Replay of the log bug: a finding with no property, or a property that is not a row of TRAIL.md and not declared, stops the run."""
    value, why = audit.STEP.output.read(fixture("audit-missing-property.json"))
    assert value is None and "`findings.0.property`" in str(why)
    out = audit.AuditOutput.model_validate_json(fixture("audit-unknown-property.json"))
    assert "not a row of TRAIL.md" in rejected(audit.verify(out, read_tree(ROOT)))
    declared = out.model_copy(update={"findings": (out.findings[0].model_copy(update={"new_property": "vague"}),)})      # declared as a proposal: accepted, and rendered as New:
    v = audit.verify(declared, read_tree(ROOT))
    assert isinstance(v, Accepted) and "New: vague" in conforming(audit.render(declared, v.checked, loop_meta()).message)


def test_replay_7_audit_quote_not_in_file() -> None:
    out = audit.AuditOutput.model_validate_json(fixture("audit-bad-quote.json"))
    v = audit.verify(out, read_tree(ROOT))
    assert isinstance(v, Accepted) and [f.found for f in v.checked.findings] == [True, False]
    rendered = audit.render(out, v.checked, loop_meta())
    assert "1 verified, 1 unverified" in rendered.files[0].text and "words that are in no file" not in rendered.files[0].text
    assert rendered.message.count("Trail: ") == 1


def a_finding(file: str) -> audit.Finding:
    return audit.Finding(file=file, property="linked", sentence="See [F](../../FINDINGS.md).", quote="[F](../../FINDINGS.md)", quote_file="FINDINGS.md")


def test_audit_rejects_finding_file_not_in_tree() -> None:
    for path in ("../../FINDINGS.md", "NO-SUCH-FILE.md"):
        out = audit.AuditOutput(findings=(a_finding(path),), clean=())
        assert path in rejected(audit.verify(out, read_tree(ROOT))), path


def test_audit_accepts_finding_file_in_tree() -> None:
    tree = read_tree(ROOT)
    good = audit.AuditOutput(findings=(a_finding("FINDINGS.md"),), clean=())
    assert isinstance(audit.verify(good, tree), Accepted)
    assert isinstance(audit.verify(audit.AuditOutput.example(), tree), Accepted)
    assert isinstance(audit.verify(audit.AuditOutput(findings=(a_finding("NO-SUCH-FILE.md"),), clean=()), tree), Rejected)


def test_audit_md_has_no_broken_link() -> None:
    f = audit.CheckedFinding(**a_finding("FINDINGS.md").model_dump(), found=True)
    out = audit.AuditOutput(findings=(f,), clean=())
    text = audit.render(out, audit.AuditChecked(findings=(f,)), loop_meta()).files[0].text
    assert "[F]" in text
    bad = [t for t in re.findall(r"\]\(([^)\s]+)\)", text) if not re.match(r"[a-z]+:", t) and not t.startswith("#") and not (ROOT / t.split("#")[0]).exists()]
    assert not bad, bad


def test_hook_tests_do_not_see_placebo_fixes() -> None:
    from ops.core.push import gather
    with unittest.mock.patch.dict(os.environ, {"PLACEBO_FIXES": "0", "GIT_DIR": "x"}):
        env = gather.clean_env()
    assert "PLACEBO_FIXES" not in env and "GIT_DIR" not in env


def test_halt_names_the_test_the_attempts_were_for() -> None:
    early = "def test_aaa_needs_fixes_left():\n    import os\n    assert os.environ.get('PLACEBO_FIXES') != '0'\n\n"
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, {**FIX_REPLY, "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}]})
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS.replace("def test_double", early + "def test_double", 1))
        git(work, "commit", "-qam", "test: tests that fail", env=env)
        r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
        assert r.returncode == 2, (r.stdout, r.stderr[-500:])
        branch = git(origin, "branch", "--list", "failed/*").stdout.split()[0]
        halt = git(origin, "log", "-1", "--format=%B", branch).stdout
        last = r.stdout.strip().splitlines()[-1]
        assert "test_triple" in last and "test_aaa" not in last and "test_triple" in halt and "test_aaa" not in halt and branch.endswith("-triple"), (last, halt)


def fake_repo(tmp: str) -> pathlib.Path:
    root = pathlib.Path(tmp)
    (root / "reports").mkdir()
    (root / "TRAIL.md").write_text("| Property | How |\n|---|---|\n| linked | x |\n| quoted | y |\n")
    (root / "FINDINGS.md").write_text("The first claim. Done.\n")
    (root / "reports" / "r.md").write_text("Nothing about those figures here, only 3 runs.\n")
    return root


def code_ctx(root: pathlib.Path, fix: bool = False, tests: bool = False) -> code.CodeCtx:
    return code.CodeCtx(read_tree(root), fix, runner_in(root) if tests else None)


def test_replay_8_code_numbers_without_receipt() -> None:
    out = code.CodeOutput.model_validate_json(fixture("code-unlinked-numbers.json"))
    with tempfile.TemporaryDirectory() as tmp:
        root = fake_repo(tmp)
        why = rejected(code.verify(out, code_ctx(root)))
        assert "85" in why or "27" in why
        better = out.model_copy(update={"edits": (Edit(file="FINDINGS.md", old="The first claim.", new="The first claim holds in 3 runs ([report](reports/r.md))."),)})      # 3 is in the linked file
        v = code.verify(better, code_ctx(root))
        assert isinstance(v, Accepted) and "3 runs" in v.checked.files[0].text and "Trail: linked" in conforming(code.render(better, v.checked, loop_meta()).message)


def test_replay_9_code_quotation_marks_on_unsourced_words() -> None:
    """Recorded, not predicted to be rejected: the step cannot tell that words in quotation marks are meant as a quotation."""
    out = code.CodeOutput.model_validate_json(fixture("code-fake-quotation.json"))
    with tempfile.TemporaryDirectory() as tmp:
        v = code.verify(out, code_ctx(fake_repo(tmp)))
    assert isinstance(v, Accepted) and "\u201cName up to ten, or none\u201d" in v.checked.files[0].text      # accepted as written


def code_output(*edits: Edit) -> code.CodeOutput:
    return code.CodeOutput(type="docs", subject="s", reason="r", properties=(), edits=tuple(edits))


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
        ctx = reproduce.TestCtx(read_tree(root), runner_in(root))

        def reproduced(*edits: Edit) -> Accepted[reproduce.TestChecked] | Rejected:
            return reproduce.verify(reproduce.TestOutput(reason="r", edits=edits), ctx)
        v = reproduced(ADD_TEST, Edit(file="tools/fixtures/f.json", old="", new="{}\n"))
        assert isinstance(v, Accepted) and v.checked.failing == ("test_triple",) and {f.path for f in v.checked.files} == {"tools/test_tools.py", "tools/fixtures/f.json"}
        assert "test_triple" in conforming(reproduce.render(reproduce.TestOutput(reason="r", edits=(ADD_TEST,)), v.checked, loop_meta()).message)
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
    for f in ("tools/push.py", "hooks/pre-push", "hooks/commit-msg", "pyproject.toml"):
        (work / f).parent.mkdir(exist_ok=True)
        shutil.copy(ROOT / f, work / f)
    shutil.copytree(ROOT / "ops", work / "ops", ignore=shutil.ignore_patterns("runs", "fixtures", "__pycache__"))
    for c in (["init", "-q", "-b", "main"], ["config", "user.name", "t"], ["config", "user.email", "t@t"], ["remote", "add", "origin", str(origin)], ["add", "-A"], ["commit", "-qm", "chore: green"],
              ["push", "-q", "origin", "main"], ["config", "core.hooksPath", "hooks"]):
        assert git(work, *c, env=env).returncode == 0, c
    return work, origin, env


def push_red_test(work: pathlib.Path, env: dict[str, str], push: tuple[str, ...] = ("python3", "tools/push.py")) -> subprocess.CompletedProcess[str]:
    """Commit a failing test on top of the green commit, then push."""
    (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
    git(work, "commit", "-qam", "test: a test that fails", env=env)
    return subprocess.run(push, cwd=work, capture_output=True, text=True, env=env)


FIX_REPLY: dict[str, object] = {"type": "fix", "subject": "the renderer no longer adds 1", "reason": "The renderer added 1.", "properties": [], "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 3"}]}


def heads(origin: pathlib.Path) -> list[str]:
    return git(origin, "log", "--format=%s", "main").stdout.splitlines()


def test_push_green_goes_through() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        (work / "DOC.md").write_text("B.\n")
        git(work, "commit", "-qam", "docs: add a doc", env=env)
        r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
        assert r.returncode == 0 and heads(origin)[0] == "docs: add a doc", r.stderr


def test_push_red_is_fixed_and_the_fix_lands_on_top() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        r = push_red_test(work, env)
        log = heads(origin)
        assert r.returncode == 0 and len(log) == 3 and log[1] == "test: a test that fails" and log[0] == "fix: the renderer no longer adds 1", (r.stderr, log)
        assert git(origin, "rev-parse", "main").stdout == git(work, "rev-parse", "HEAD").stdout
        assert "FAIL test_triple" in git(origin, "log", "-1", "--format=%B", "main").stdout and not git(origin, "branch", "--list", "failed/*").stdout


def test_bare_push_of_a_red_main_is_refused() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env, push=("git", "push", "origin", "main"))
        assert r.returncode != 0 and git(origin, "rev-parse", "main").stdout == before and "push refused" in r.stderr
        assert git(work, "log", "-1", "--format=%s").stdout.startswith("fix: ")        # the fix waits locally; the next push carries it
        assert git(work, "push", "origin", "main", env=env).returncode == 0 and len(heads(origin)) == 3


def test_three_failed_fixes_push_a_failed_branch_and_leave_main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        bad_edit = {"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}
        work, origin, env = sandbox(tmp, {**FIX_REPLY, "edits": [bad_edit]})
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env)
        branches = git(origin, "branch", "--list", "failed/*").stdout.split()
        assert r.returncode == 2 and len(branches) == 1 and re.fullmatch(r"failed/\d{4}-\d\d-\d\d-triple", branches[0]) and branches[0] in r.stdout.strip().splitlines()[-1], (r.stdout, r.stderr[-500:])
        assert git(origin, "rev-parse", "main").stdout == before
        log = git(origin, "log", "--format=%s", branches[0]).stdout.splitlines()
        assert log[-2] == "test: a test that fails"
        assert sum(s.startswith("chore(hooks): failed attempt to fix") for s in log) == 3 and "test_triple" in git(origin, "show", f"{branches[0]}:tools/test_tools.py").stdout
        assert log[0] == "chore(hooks): halted: the fix attempts are used up" and f"the test test_triple failed after 3 attempts; the branch {branches[0]} holds them" in git(origin, "log", "-1", "--format=%B", branches[0]).stdout


def test_a_halted_test_is_not_attempted_again_while_its_branch_stands_and_another_test_is() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, {**FIX_REPLY, "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}]})
        assert push_red_test(work, env).returncode == 2
        branch = git(origin, "branch", "--list", "failed/*").stdout.split()[0]
        head = git(work, "rev-parse", "HEAD").stdout
        r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
        assert r.returncode not in (0, 2) and branch in r.stderr and git(work, "rev-parse", "HEAD").stdout == head, r.stderr      # nothing was attempted: no new commit
        assert git(origin, "branch", "--list", "failed/*").stdout.split() == [branch]
    from ops.core.push.shapes import Fix, Red, Refuse
    red = Red(output="", fails=("FAIL test_other - x",), fixes_left=3, has_model=True, head_is_pushed=True, tree_is_clean=True, failed_branches=(branch,))
    assert push_pure.decide(red) == Fix(red=red)      # a different failing test is attempted
    assert isinstance(push_pure.decide(red.model_copy(update={"fails": ("FAIL test_triple - x",)})), Refuse)


def test_the_limit_on_attempts_has_one_home() -> None:
    from ops.core import attempts
    from ops.core.push import retry
    from ops.eng import drive as eng_drive
    state = BranchState(request=None, design=DESIGN, untested=(), red=True, unmet=None, ahead=True, halted=False, designs=1, redesigns=0, spent=Spent(code=2))
    assert next_action(state) == DoCode() and len(retry.rounds()) == attempts.ATTEMPTS + 1 and eng_drive.code_step().settings.rounds == attempts.ATTEMPTS == 3
    with unittest.mock.patch.object(attempts, "ATTEMPTS", 2):
        assert next_action(state) == DoRedesign() and len(retry.rounds()) == 3 and eng_drive.code_step().settings.rounds == 2


def test_a_failed_branch_is_resolved_when_its_test_is_on_main() -> None:
    """Pure: a branch is resolved when the first FAIL line of its message names a test of main; no FAIL line, never."""
    message = "Failed attempt to fix the failing test test_a\n\nFAIL test_a - boom\nFAIL test_b - boom\n"
    assert failing_test(message) == "test_a" and failing_test("A message\n") is None
    branches = tuple(Branch(name=f"failed/2026-12-19-{n}", test=failing_test(m)) for n, m in (("a", message), ("b", "FAIL test_b - x"), ("c", "no failure line")))
    assert [b.name for b in resolved(branches, frozenset({"test_a", "test_c"}))] == ["failed/2026-12-19-a"]


def test_tidy_deletes_a_failed_branch_only_once_its_test_is_on_main() -> None:
    """The eng operation, woken with --tidy, lists the remote's failed/ branches and deletes the resolved ones, saying so in one line."""
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, {**FIX_REPLY, "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}]})
        assert push_red_test(work, env).returncode == 2
        branch = git(origin, "branch", "--list", "failed/*").stdout.split()[0]

        def tidy_now() -> subprocess.CompletedProcess[str]:
            return subprocess.run(["python3", "-m", "ops.eng", "--tidy"], cwd=work, capture_output=True, text=True, env=env)
        r = tidy_now()
        assert r.returncode == 0 and r.stdout == "" and git(origin, "branch", "--list", "failed/*").stdout.split() == [branch], r.stderr      # test_triple is not on main yet
        git(work, "reset", "-q", "--hard", "origin/main", env=env)
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        (work / "tools" / "calc.py").write_text((work / "tools" / "calc.py").read_text().replace(" + 1", ""))
        git(work, "commit", "-qam", "fix: the test with its fix", env=env)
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
            git(work, "commit", "--no-verify", "-qm", "docs: a doc " + marker, env=env)      # made where the commit-msg hook is off
            r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
            assert r.returncode != 0 and git(origin, "rev-parse", "main").stdout == before and "skip its workflows" in r.stderr, (marker, r.stderr)


def test_push_of_a_range_with_one_bad_commit_is_refused() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        before = git(origin, "rev-parse", "main").stdout
        for i, msg in enumerate(("docs: first", "wip", "docs: third")):
            (work / "DOC.md").write_text(f"{i}\n")
            git(work, "commit", "--no-verify", "-qam", msg, env=env)
        r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
        assert r.returncode != 0 and git(origin, "rev-parse", "main").stdout == before and "header_form" in r.stderr and r.stderr.count("header_form") == 1, r.stderr


def test_commit_msg_hook_rejects_and_accepts_in_a_temporary_repository() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, _, env = sandbox(tmp, FIX_REPLY)
        (work / "DOC.md").write_text("x\n")
        git(work, "add", "-A", env=env)
        bad = git(work, "commit", "-qm", "wip", env=env)
        assert bad.returncode != 0 and "header_form" in bad.stderr and "A valid message" in bad.stderr and git(work, "log", "-1", "--format=%s").stdout.strip() == "chore: green"
        assert git(work, "commit", "-qm", "docs: add a doc", env=env).returncode == 0 and git(work, "log", "-1", "--format=%s").stdout.strip() == "docs: add a doc"


def test_push_to_another_branch_is_not_checked() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        git(work, "checkout", "-qb", "feature", env=env)
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        git(work, "commit", "-qam", "test: red", env=env)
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
    stored = json.loads(records[-1].read_text().splitlines()[0])
    assert isinstance(stored["output"], dict)
    stored["output"].pop("numbers_checked", None)      # earlier audits stored a count the model made up; the shape no longer has it
    again = rerender(audit.STEP, StepRecord.model_validate_json(json.dumps(stored))).files[0].text
    assert again == re.sub(r" Numbers checked: \d+\.", "", (ROOT / "AUDIT.md").read_text()), "AUDIT.md differs from the one regenerated from the latest stored record"


def test_stored_records_fit_the_record_shape() -> None:
    n = 0
    for p in sorted((ROOT / "ops").glob("*/runs/*/record.jsonl")) + sorted((ROOT / "ops").glob("*/*/runs/*/record.jsonl")):
        StepRecord.model_validate_json(p.read_text().splitlines()[0])
        n += 1
    assert n >= 9


KNOWN = Known(properties=frozenset({"fair", "linked"}), scopes=frozenset({"audit", "eng", "core", "hooks"}), trials=frozenset({"prime"}))


def test_every_commit_type_and_some_valid_messages_parse() -> None:
    for t in get_args(CommitType):
        assert isinstance(commit_msg.parse(f"{t}: add a thing", KNOWN), Commit), t
    for text in ("fix(hooks): refuse a bad push\n\nWhy it failed.\n\nTrail: fair\n", "run(prime): records of run 2026-12-19-0959\n", "audit: 2 findings\n\nTrail: fair\nTrail: linked\nNew: vague\n",
                 "docs(core): say it once\n\nA body\nof two lines, with a Note: inside.\n"):
        c = commit_msg.parse(text, KNOWN)
        assert isinstance(c, Commit) and commit_msg.render(c) == text, (text, c)


def test_each_commit_rule_rejects_its_fault_naming_the_line() -> None:
    """One message per rule; the rule's name and the line at fault are in the reason."""
    faults = {"skip_marker": "fix(core): x [skip ci]", "header_form": "wip", "first_line_fits": "feat: " + "x" * 70, "subject_is_one_sentence": "feat: Add a thing. Then another",
              "subject_is_not_a_banned_word": "feat: update", "second_line_is_blank": "feat: x\nbody", "scope_exists": "feat(nope): x", "trailer_key_is_allowed": "feat: x\n\nSigned-off-by: a",
              "trail_is_a_property": "feat: hi\n\nTrail: nothing", "trailer_is_in_the_block": "feat: x\n\nbody\nTrail: fair", "fits_the_types": "wip: x"}
    assert set(faults) == {r.__name__ for r in commit_msg.RULES}, "a rule without a test"
    for rule, text in faults.items():
        assert rule in {r.rule for r in commit_msg.rejections(text, KNOWN)}, (rule, text)
    for text, line in {"fix(core): x [skip ci]": "line 1", "feat: x\n\nbody\n\nskip-checks: true": "line 5", "feat: x\n\nbody [CI SKIP]": "line 3", "feat: x\n\nTrail: bad": "line 3",
                       "run(core): x": "scope 'core'", "feat: Fix.": "full stop", "feat: x\n\nText.\n\nNote: y": "line 5"}.items():
        r = commit_msg.parse(text, KNOWN)
        assert isinstance(r, Rejected) and line in r.reason, (text, r)


def conforming(message: str) -> str:
    """A message a script built must parse; returns it."""
    assert isinstance(commit_msg.parse(message, None), Commit), message
    return message


def test_the_messages_of_the_fix_round_conform() -> None:
    fails = ("FAIL test_a - boom", "FAIL test_b - boom")
    fixed = conforming(push_pure.fix_message(fails, commit_msg.render(Commit(type="docs", subject="why", body="Because.", trail=("fair",))), ""))
    assert fixed.startswith("fix: why") and "FAIL test_a" in fixed and fixed.endswith("Trail: fair\n")
    failed = conforming(push_pure.fix_message(fails, None, "it\nbroke"))
    assert failed.startswith("chore(hooks): failed attempt") and "FAIL test_b" in failed and "The fix was rejected: it broke" in failed


def test_each_push_rule_and_what_the_tests_decide() -> None:
    from ops.core.push.shapes import Allow, Fix, Green, Red, Refuse
    red = Red(output="", fails=("FAIL test_a - x",), fixes_left=2, has_model=True, head_is_pushed=True, tree_is_clean=True)
    broken = {"no_failed_branch_stands_for_this_test": red.model_copy(update={"failed_branches": ("failed/2026-12-19-a",)}), "fix_rounds_are_left": red.model_copy(update={"fixes_left": 0}), "a_model_is_here": red.model_copy(update={"has_model": False}),
              "head_is_the_pushed_commit_and_the_tree_is_clean": red.model_copy(update={"tree_is_clean": False})}
    assert set(broken) == {r.__name__ for r in push_pure.FIX_BLOCKERS} and not check(push_pure.FIX_BLOCKERS, red)
    for name, r in broken.items():
        assert [x.rule for x in check(push_pure.FIX_BLOCKERS, r)] == [name] and isinstance(push_pure.decide(r), Refuse)
    assert isinstance(push_pure.decide(Green()), Allow) and push_pure.decide(red) == Fix(red=red)
    both = push_pure.decide(red.model_copy(update={"fixes_left": 0, "has_model": False}))
    assert isinstance(both, Refuse) and "the fix attempts are used up; there is no model here" in both.reasons[1]
    push = Push(sha="a", log="abc1234\x00wip\n\x01", known=KNOWN, commits=())
    assert [x.rule for x in check(push_pure.PUSH_RULES, push)] == ["commits_fit_the_schema"] and not check(push_pure.PUSH_RULES, push.model_copy(update={"log": "abc1234\x00docs: x\n\x01"}))
    assert push_pure.main_update("refs/heads/main aaa refs/heads/main bbb\n") == ("aaa", "bbb") and push_pure.main_update("refs/heads/x aaa refs/heads/x bbb\n") is None
    assert push_pure.main_update("refs/heads/test/smoke aaa refs/heads/test/smoke bbb\nrefs/heads/failed/x ccc refs/heads/failed/x ddd\n") is None      # a test branch is not checked


def pushed(type: str | None, scope: str | None, *touches: str) -> Push:
    """A push of one commit; each touch is `<status> <path>`."""
    return Push(sha="a", log="", known=KNOWN, commits=(Pushed(sha="abc1234", type=type, scope=scope, touches=tuple(Touch(status=t[0], path=t[2:]) for t in touches)),))


def test_push_facts_count_the_lines_each_touch_added() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = pathlib.Path(tmp)
        for c in (["init", "-q", "-b", "main"], ["config", "user.name", "t"], ["config", "user.email", "t@t"]):
            assert git(repo, *c).returncode == 0
        (repo / "gone.txt").write_text("a\nb\n")
        (repo / "new.txt").write_text("x\n")
        git(repo, "add", "-A"), git(repo, "commit", "-qm", "chore: first")
        (repo / "new.txt").write_text("x\n1\n2\n3\n")
        (repo / "gone.txt").unlink()
        git(repo, "add", "-A"), git(repo, "commit", "-qm", "chore: second")
        sha, old = (git(repo, "rev-parse", r).stdout.strip() for r in ("HEAD", "HEAD~1"))
        before = os.getcwd()
        os.chdir(repo)
        try:
            facts = gather.push_facts(sha, old)
        finally:
            os.chdir(before)
    assert {(t.path, t.status, t.added) for t in facts.commits[0].touches} == {("new.txt", "M", 3), ("gone.txt", "D", 0)}


def test_a_push_rule_refuses_a_change_to_a_run_folder_except_its_report_and_charts() -> None:
    rule = push_pure.run_folders_are_not_edited
    for ok in ("A trials/prime/runs/2026-12-20-0900/calls.jsonl", "M trials/prime/runs/2026-12-20-0900/RESULTS.md", "M trials/prime/runs/2026-12-20-0900/wrong.svg",
               "M trials/prime/trial.yaml", "D trials/prime/PLAN.md", "A ops/audit/runs/2026-12-20-0900/record.jsonl"):
        assert rule(pushed("run", "prime", ok)) is None, ok
    for bad in ("M trials/prime/runs/2026-12-20-0900/calls.jsonl", "D trials/prime/runs/2026-12-20-0900/calls.jsonl", "D trials/prime/runs/2026-12-20-0900/RESULTS.md",
                "M ops/eng/code/runs/2026-12-20-0900/record.jsonl", "M trials/property-framework/runs/table.csv"):
        why = rule(pushed("fix", None, "A trials/x/PLAN.md", bad))
        assert why and bad in why, bad


def test_a_push_rule_wants_a_run_commit_for_a_new_run_folder() -> None:
    rule = push_pure.a_run_folder_comes_from_a_run_commit
    new = "A trials/prime/runs/2026-12-20-0900/calls.jsonl"
    assert rule(pushed("run", "prime", new, "A trials/prime/runs/2026-12-20-0900/RESULTS.md")) is None
    assert rule(pushed("fix", "docs", "A trials/prime/runs/2026-12-20-0900/RESULTS.md", "M trials/prime/runs/2026-12-17-1718/RESULTS.md")) is None      # not a run's records
    for type, scope in (("fix", None), ("chore", "prime"), ("run", None), ("run", "quota"), (None, None)):
        why = rule(pushed(type, scope, new))
        assert why and new[2:] in why, (type, scope)
    assert rule(pushed("run", "key-errors", "M trials/key-errors/runs/2026-12-20-0900/calls.jsonl")) is None      # that file is changed, not added: the other rule refuses it


def test_the_files_of_each_pushed_commit_are_read_from_git_logs() -> None:
    log = "abc1234\x00run(prime): records of run 2026-12-20-0900\n\x01\ndef5678\x00wip\n\x01\n"
    files = "\x01abc1234\n\nA\ttrials/prime/runs/x/calls.jsonl\nM\ttrials/prime/runs/x/RESULTS.md\n\x01def5678\n\nD\tREADME.md\n"
    got = push_pure.pushed_commits(log, files)
    assert [(c.sha, c.type, c.scope, [(t.status, t.path) for t in c.touches]) for c in got] == [
        ("abc1234", "run", "prime", [("A", "trials/prime/runs/x/calls.jsonl"), ("M", "trials/prime/runs/x/RESULTS.md")]), ("def5678", None, None, [("D", "README.md")])]


def test_the_runner_returns_every_rejection_at_once() -> None:
    def positive(n: int) -> str | None:
        return None if n > 0 else "not positive"

    def even(n: int) -> str | None:
        return None if n % 2 == 0 else "not even"
    assert check((positive, even), -3) == (Rejection(rule="positive", reason="not positive"), Rejection(rule="even", reason="not even"))
    assert check((positive, even), 2) == ()
    both = commit_msg.parse("wip: x [skip ci]\n\nTrail: bad", KNOWN)
    assert isinstance(both, Rejected) and {"skip_marker", "fits_the_types", "trail_is_a_property"} <= {l.split(":")[0] for l in both.reason.splitlines()}


def test_a_log_is_checked_commit_by_commit() -> None:
    log = "abc1234\x00feat: fine\n\x01def5678\x00wip\n\x01"
    assert [x.split(":")[0] for x in commit_msg.unparsed(log, KNOWN)] == ["def5678"]


# ---- the eng operation: a request on a branch, from design to main ------------------------------------------------------

DESIGN = Design(standard_way="Multiplying is the usual way; this design uses it.", behaviours=(Behaviour(id="triple_of_two", statement="triple(2) is 6"),), unchanged=False,
                smallest=("triple multiplies by three",), delete=(), net_lines=0, budget_reason="One expression changes, so no line is added or removed.", touches=("tools/calc.py",), out_of_scope=())
TEST_REPLY: dict[str, object] = {"reason": "triple_of_two", "edits": [{"file": "tools/test_tools.py", "old": '\n\nif __name__ == "__main__":',
                                                                       "new": '\n\ndef test_triple_of_two():\n    assert calc.triple(2) == 6\n\nif __name__ == "__main__":'}]}
UNUSED = "\ndef unused():\n    return 0\n"


def eng_model(calls: list[str], design: object, test: object, code: object, opus_unavailable: bool = False) -> Model:
    """A model that answers each eng step with the reply given for it, and notes `step:model` of every call."""
    def model(s: Settings, text: str, cwd: str | None) -> Reply | CallFailed:
        step = next(k for k, w in (("design", "You are designing"), ("test", "You are writing failing"), ("code", "You are changing")) if text.startswith(w))
        calls.append(f"{step}:{s.model}")
        if opus_unavailable and s.model == "opus":
            return CallFailed("There's an issue with the selected model (opus). It may not exist or you may not have access to it.")
        said = design[min(calls.count("design:sonnet") + calls.count("design:opus") - 1, len(design) - 1)] if step == "design" and isinstance(design, tuple) else design
        return Reply(json.dumps({"design": said, "test": test, "code": code}[step]), 1, 0.0, ())      # a lookup of three fixed names
    return model


def request_branch(work: pathlib.Path, env: dict[str, str], name: str = "triple") -> None:
    git(work, "checkout", "-qb", f"request/{name}", env=env)
    git(work, "commit", "-q", "--allow-empty", "-m", f"request: change {name}\n\nThe triple function adds 1; it must only multiply.", env=env)


def driven(work: pathlib.Path, model: Model) -> tuple[int, str]:
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):      # a step's own report of failing tests must not look like a failing test of this run
        return drive(work, model), out.getvalue()


def design_on_main(origin: pathlib.Path) -> DesignRecord:
    return DesignRecord.model_validate_json(git(origin, "show", "main:ops/eng/runs/triple/design.json").stdout)


def test_next_action_is_a_function_of_the_branch() -> None:
    base = BranchState(request=None, design=None, untested=(), red=False, unmet=None, ahead=True, halted=False, designs=0, redesigns=0, spent=Spent())
    spent = Spent(design=1, test=1, code=4)
    for state, want in (
            (base.model_copy(update={"request": "r", "ahead": False}), DoDesign()),
            (base.model_copy(update={"request": "r", "spent": Spent(design=1)}), GiveUp(step="design", reason="no design was accepted")),
            (base.model_copy(update={"request": "r", "design": DESIGN, "untested": ("triple_of_two",), "red": True}), DoTest()),
            (base.model_copy(update={"design": DESIGN.model_copy(update={"unchanged": True}), "untested": ("triple_of_two",), "unmet": "grew"}), DoCode()),
            (base.model_copy(update={"design": DESIGN, "red": True}), DoCode()),
            (base.model_copy(update={"design": DESIGN, "unmet": "the code grew"}), DoCode()),
            (base.model_copy(update={"red": True}), DoCode()),
            (base.model_copy(update={"design": DESIGN, "red": True, "spent": Spent(code=3), "designs": 1}), DoRedesign()),
            (base.model_copy(update={"design": DESIGN, "unmet": "grew", "spent": Spent(code=3), "designs": 2, "redesigns": 1}), GiveUp(step="code", reason="grew")),
            (base.model_copy(update={"request": "r", "halted": True}), GiveUp(step="eng", reason="halted: add a commit of type request to this branch to take it up again")),
            (base.model_copy(update={"design": DESIGN}), Land()),
            (base.model_copy(update={"red": True, "spent": spent}), GiveUp(step="code", reason="the tests still fail")),
            (base.model_copy(update={"design": DESIGN, "untested": ("triple_of_two",), "spent": spent}), GiveUp(step="test", reason="no failing test names: triple_of_two")),
            (base.model_copy(update={"ahead": False}), GiveUp(step="eng", reason="no request commit and no failing test on this branch"))):
        assert next_action(state) == want, (state, want)


def test_a_request_lands_through_design_test_and_code() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        request_branch(work, env)
        calls: list[str] = []
        rc, said = driven(work, eng_model(calls, DESIGN.model_dump(), TEST_REPLY, FIX_REPLY))
        log = heads(origin)
        assert rc == 0 and calls == ["design:opus", "test:sonnet", "code:sonnet"], (said, calls)
        assert log[0] == "fix: the renderer no longer adds 1" and "test(eng): failing tests for what was asked" in log and "chore(eng): design of request triple" in log and "request: change triple" in log
        assert "x * 3\n" in git(origin, "show", "main:tools/calc.py").stdout and design_on_main(origin).model == "opus"
        assert not git(origin, "branch", "--list", "request/*").stdout, "the request branch is cleared"


def test_a_design_that_changes_no_behaviour_skips_the_test_step() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        (work / "tools" / "calc.py").write_text((work / "tools" / "calc.py").read_text() + UNUSED)
        git(work, "commit", "-qam", "chore: add a function nothing uses", env=env)
        assert subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env).returncode == 0
        request_branch(work, env)
        design = DESIGN.model_copy(update={"unchanged": True, "delete": ("unused",), "net_lines": -3}).model_dump()
        reduction = {**FIX_REPLY, "type": "refactor", "subject": "delete the function nothing uses", "edits": [{"file": "tools/calc.py", "old": UNUSED, "new": ""}]}
        calls: list[str] = []
        rc, said = driven(work, eng_model(calls, design, TEST_REPLY, reduction))
        assert rc == 0 and calls == ["design:opus", "code:sonnet"], (said, calls)
        assert "unused" not in git(origin, "show", "main:tools/calc.py").stdout


def test_design_ids_must_be_unique() -> None:
    twice = DESIGN.model_copy(update={"behaviours": DESIGN.behaviours + DESIGN.behaviours})
    assert "repeated: ['triple_of_two']" in rejected(design_step.verify(twice, design_step.DesignCtx("x")))
    ok = design_step.verify(DESIGN, design_step.DesignCtx("x"))
    assert isinstance(ok, Accepted) and "design.json" in design_step.render(DESIGN, ok.checked, loop_meta()).files[0].path
    assert conforming(design_step.render(DESIGN, ok.checked, loop_meta()).message).startswith("chore(eng): design of request x")


def test_a_behaviour_with_no_failing_test_is_rejected() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        ctx = reproduce.TestCtx(read_tree(root), runner_in(root), DESIGN)
        asked = reproduce.TestOutput(reason="r", edits=(ADD_TEST,))      # a failing test named test_triple: it names no behaviour of the design
        assert "triple_of_two" in rejected(reproduce.verify(asked, ctx))
        assert isinstance(reproduce.verify(asked, reproduce.TestCtx(ctx.tree, ctx.tests, DESIGN.model_copy(update={"behaviours": (Behaviour(id="triple", statement="s"),)}))), Accepted)


def test_code_over_the_budget_or_leaving_a_deletion_is_rejected_with_the_count() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        fix = Edit(file="tools/calc.py", old="x * 3 + 1", new="x * 3")

        def judged(design: Design, edit: Edit) -> Accepted[code.CodeChecked] | Rejected:
            return code.verify(code_output(edit), code.CodeCtx(read_tree(root), True, runner_in(root), design))
        assert "changed by +2 lines; the design allows at most +0" in rejected(judged(DESIGN, fix.model_copy(update={"new": "x * 3\n    # a\n    # b"})))
        assert "outside" in rejected(judged(DESIGN.model_copy(update={"touches": ("tools/other.py",)}), fix))
        assert "still there: ['double']" in rejected(judged(DESIGN.model_copy(update={"delete": ("double",)}), fix))
        assert "nothing was done" in rejected(judged(DESIGN, Edit(file="tools/calc.py", old="x * 3 + 1", new="x * 3 + 1")))
        assert isinstance(judged(DESIGN, fix), Accepted)


def test_design_touches_allow_a_document_design_touches_allow_a_document() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=False)
        design = DESIGN.model_copy(update={"touches": ("DOC.md", "tools/calc.py")})
        edits = (Edit(file="DOC.md", old="A sentence.", new="A better sentence."), Edit(file="tools/calc.py", old="x + x", new="x * 2"))
        v = code.verify(code_output(*edits), code.CodeCtx(read_tree(root), True, runner_in(root), design))
        assert isinstance(v, Accepted), rejected(v)
        assert any(f.path == "DOC.md" and "A better sentence." in f.text for f in v.checked.files)


def test_design_forbids_tests_fixtures_evidence_github_design_forbids_tests_fixtures_evidence_github() -> None:
    named = ("DOC.md", "tools/test_tools.py", "tools/fixtures/f.json", "trials/x/runs/a.md", "trials/x/PREDICTIONS-v2.md", ".github/workflows/w.yml")
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=False)
        for p in named[2:]:
            (root / p).parent.mkdir(parents=True, exist_ok=True)
            (root / p).write_text("old text\n")
        design = DESIGN.model_copy(update={"touches": named + ("tools/calc.py",)})
        ctx = code.CodeCtx(read_tree(root), True, runner_in(root), design)
        ok = code.verify(code_output(Edit(file="DOC.md", old="A sentence.", new="A better sentence."), Edit(file="tools/calc.py", old="x + x", new="x * 2")), ctx)
        assert isinstance(ok, Accepted), rejected(ok)
        for p in named[1:]:
            old = "def test_double" if p == "tools/test_tools.py" else "old text"
            assert "not allowed here" in rejected(code.verify(code_output(Edit(file=p, old=old, new="new text")), ctx)), p


def test_design_delete_path_counts_as_named_design_delete_path_counts_as_named() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=False)
        design = DESIGN.model_copy(update={"touches": ("tools/calc.py",), "delete": ("DOC.md",)})
        v = code.verify(code_output(Edit(file="DOC.md", old="A sentence.\n", new="")), code.CodeCtx(read_tree(root), True, runner_in(root), design))
        why = v.reason if isinstance(v, Rejected) else ""
        assert "outside" not in why and "not allowed here" not in why, why


def test_a_model_is_shown_the_failing_tests_and_not_what_other_tests_printed() -> None:
    from ops.eng.pure import failures
    run = "ok   test_a\nnoise of a test\nFAIL test_b - the reason\nmore of the reason\nok   test_c\nFAIL test_d - x\n"
    assert failures(run) == "FAIL test_b - the reason\nmore of the reason\nFAIL test_d - x"
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        (root / "tools" / "test_tools.py").write_text(FAILING_TESTS.replace("    assert calc.triple(2) == 6", "    print('x' * 3000)\n    assert calc.triple(2) == 6"))
        why = rejected(code.verify(code_output(Edit(file="tools/calc.py", old="x * 3 + 1", new="x * 4")), code.CodeCtx(read_tree(root), True, runner_in(root))))
        assert "FAIL test_triple" in why and "xxxxx" not in why


def test_three_red_rounds_ask_for_a_redesign_and_three_more_halt_the_branch() -> None:
    """Rounds are ATTEMPTS per design; the design is asked again once, with the failure; then the work halts with one line, on the branch too, and a push does not wake it, a request commit does."""
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        request_branch(work, env)
        before = git(origin, "rev-parse", "main").stdout
        calls: list[str] = []
        wrong = {**FIX_REPLY, "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}]}
        model = eng_model(calls, DESIGN.model_dump(), TEST_REPLY, wrong)
        rc, said = driven(work, model)
        assert rc == 1 and calls.count("code:sonnet") == 6 and calls.count("design:opus") == 2, (said, calls)
        assert said.splitlines()[-1].startswith("the code step (rejected after 3 rounds: tests fail after the edits: FAIL test_triple_of_two") and said.endswith(" failed after 3 attempts; the branch request/triple holds them\n"), said
        log = git(origin, "log", "--format=%s", "request/triple").stdout.splitlines()
        assert log[0] == "chore(eng): halted: the code step failed after 3 attempts" and "chore(eng): design 2 of request triple" in log and git(origin, "rev-parse", "main").stdout == before
        (work / "DOC.md").write_text("an ordinary push\n")
        git(work, "add", "-A", env=env)
        git(work, "commit", "-qm", "docs: an ordinary push", env=env)
        calls.clear()
        rc, said = driven(work, model)
        assert rc == 1 and calls == [] and "halted: add a commit of type request" in said, (said, calls)
        git(work, "commit", "-q", "--allow-empty", "-m", "request: try again\n\nThe redesign path exists now.", env=env)
        rc, said = driven(work, eng_model(calls, DESIGN.model_dump(), TEST_REPLY, FIX_REPLY))
        assert rc == 0 and calls == ["code:sonnet"] and "x * 3\n" in git(origin, "show", "main:tools/calc.py").stdout, (said, calls)


WRONG_FIX: dict[str, object] = {**FIX_REPLY, "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 4"}]}


def counting_claude(tmp: str) -> pathlib.Path:
    """Make the sandbox's fake `claude` log its arguments, one file per call; returns the folder of logs."""
    calls = pathlib.Path(tmp, "calls")
    calls.mkdir()
    (pathlib.Path(tmp) / "bin" / "claude").write_text(f'#!/bin/sh\nd="{calls}"\nn=$(ls "$d" | wc -l)\nprintf \'%s\\n\' "$@" > "$d/call$n"\ncat "$FAKE_REPLY"\n')
    return calls


def logged(calls: pathlib.Path) -> list[str]:
    return [p.read_text() for p in sorted(calls.iterdir(), key=lambda p: int(p.name[4:]))]


def test_three_attempts_make_three_calls() -> None:
    from ops.core.step import Settings
    from ops.eng import drive as eng_drive
    assert Settings().rounds == 2 and eng_drive.code_step().settings.rounds == 3
    with tempfile.TemporaryDirectory() as tmp:      # the hook's fix of a red push
        work, origin, env = sandbox(tmp, WRONG_FIX)
        calls = counting_claude(tmp)
        r = push_red_test(work, env)
        assert r.returncode == 2 and git(origin, "branch", "--list", "failed/*").stdout.split() and len(logged(calls)) == 3, (r.stderr[-300:], len(logged(calls)))
    with tempfile.TemporaryDirectory() as tmp:      # the check workflow's fix of a red main
        work, origin, env = sandbox(tmp, WRONG_FIX)
        calls = counting_claude(tmp)
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        git(work, "commit", "-qam", "test: a test that fails", env=env)
        assert git(work, "push", "--no-verify", "-q", "origin", "main", env=env).returncode == 0
        git(work, "commit", "--no-verify", "--allow-empty", "-qm", "chore(eng): wake the check", env=env)
        r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
        assert r.returncode == 2 and git(origin, "branch", "--list", "failed/*").stdout.split() and len(logged(calls)) == 3, (r.stderr[-300:], len(logged(calls)))
    with tempfile.TemporaryDirectory() as tmp:      # eng's code rounds on a request branch
        work, origin, env = sandbox(tmp, FIX_REPLY)
        request_branch(work, env)
        calls_made: list[str] = []
        driven(work, eng_model(calls_made, DESIGN.model_dump(), TEST_REPLY, WRONG_FIX))
        first = calls_made.index("code:sonnet")
        assert calls_made[first:first + 4] == ["code:sonnet"] * 3 + ["design:opus"], calls_made


def test_rejection_is_carried_into_the_next_attempt() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, WRONG_FIX)
        calls = counting_claude(tmp)
        push_red_test(work, env)
        said = logged(calls)
        assert len(said) == 3 and "tests fail after the edits" not in said[0], len(said)
        for later in said[1:]:
            assert "tests fail after the edits" in later and "x * 4" in later


def test_a_design_the_code_cannot_meet_is_revised_once_and_the_code_meets_the_revision() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        request_branch(work, env)
        calls: list[str] = []
        strict = DESIGN.model_copy(update={"net_lines": -3}).model_dump()      # the fix changes no line count: this budget cannot be met
        revised = {**DESIGN.model_dump(), "on_failure": "The budget was a reduction the request does not ask for."}
        rc, said = driven(work, eng_model(calls, (strict, revised), TEST_REPLY, FIX_REPLY))
        assert rc == 0 and calls == ["design:opus", "test:sonnet"] + ["code:sonnet"] * 3 + ["design:opus", "code:sonnet"], (said, calls)
        assert design_on_main(origin).design.net_lines == -3 and "design-2.json" in git(origin, "ls-tree", "-r", "--name-only", "main").stdout


def test_a_code_edit_outside_what_the_design_touches_is_rejected_naming_the_file() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        (root / "tools" / "other.py").write_text("x = 1\n")
        why = rejected(code.verify(code_output(Edit(file="tools/other.py", old="x = 1", new="x = 2")), code.CodeCtx(read_tree(root), True, runner_in(root), DESIGN)))
        assert "tools/other.py" in why and "tools/calc.py" in why


def test_a_branch_with_a_red_test_and_no_request_goes_straight_to_code() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        git(work, "checkout", "-qb", "request/red", env=env)
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        git(work, "commit", "-qam", "test: a test that fails", env=env)
        calls: list[str] = []
        rc, said = driven(work, eng_model(calls, DESIGN.model_dump(), TEST_REPLY, FIX_REPLY))
        assert rc == 0 and calls == ["code:sonnet"] and heads(origin)[0] == "fix: the renderer no longer adds 1", (said, calls)


def test_the_design_falls_back_to_sonnet_and_says_so() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        request_branch(work, env)
        calls: list[str] = []
        rc, said = driven(work, eng_model(calls, DESIGN.model_dump(), TEST_REPLY, FIX_REPLY, opus_unavailable=True))
        assert rc == 0 and calls[:2] == ["design:opus", "design:sonnet"] and design_on_main(origin).model == "sonnet", (said, calls)


def test_tidy_deletes_a_request_branch_whose_tip_is_in_main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        git(work, "push", "-q", "origin", "HEAD:refs/heads/request/merged", env=env)
        request_branch(work, env, "open")
        git(work, "push", "-q", "origin", "HEAD", env=env)
        r = subprocess.run(["python3", "-m", "ops.eng", "--tidy"], cwd=work, capture_output=True, text=True, env=env)
        assert r.stdout == "deleted request/merged: its tip is in main\n" and git(origin, "branch", "--list", "request/*").stdout.split() == ["request/open"], (r.stdout, r.stderr)


def tests() -> Iterator[tuple[str, Callable[[], None]]]:
    names = sorted(n for n, f in globals().items() if n.startswith("test_") and callable(f))
    for n in ["test_mypy_strict"] + [x for x in names if x != "test_mypy_strict"]:
        yield n, globals()[n]


def test_a_test_that_exits_the_process_is_a_failed_test_and_the_rest_run() -> None:
    ran: list[str] = []
    with contextlib.redirect_stdout(io.StringIO()) as out:
        failed = run_all([("exits", lambda: sys.exit("refused")), ("after", lambda: ran.append("after"))])
    assert failed == 1 and ran == ["after"] and "FAIL exits - refused" in out.getvalue(), out.getvalue()


FORMS = ROOT / "ops" / "trial" / "fixtures" / "forms"
REASON = "I expect most of them to be right, but a few depend on details I could miss."


def forms_run(folder: pathlib.Path, *args: str) -> tuple[list[dict[str, object]], str, dict[str, list[str]], str]:
    """A dry run; the calls, RESULTS.md, the solver inputs of steps.jsonl by arm, and the run folder's copy of trial.yaml."""
    seen: dict[str, Any] = {}

    def grab(out: pathlib.Path) -> None:
        seen["steps"] = [json.loads(x) for x in (out / "steps.jsonl").read_text().splitlines()]
        seen["trial"] = (out / "trial.yaml").read_text()
    calls, md = dry(folder, *args, inspect=grab)
    inputs: dict[str, list[str]] = {}
    for s in seen["steps"]:
        if s["op"] == "solve":
            inputs.setdefault(s["arm"], []).append(s["input"])
    return calls, md, inputs, seen["trial"]


def test_arm_without_form_asked_as_today() -> None:
    _, _, inputs, _ = forms_run(PRIME, "--repeats", "1")
    assert set(inputs) == {"none", "placebo", "placebo-2", "prime", "prime-logic", "prime-judgment"}
    for arm, texts in inputs.items():
        for t in texts:
            assert "JSON Schema of the reply" in t and "One JSON value of the shape above" in t and "One valid reply" in t, arm
            assert '"value": 4' in t and REASON in t, arm


def test_an_arm_with_no_form_gets_the_recorded_input() -> None:
    """The input built today for arm `none`, task `wrong` is, character for character, that of a real call of the 19 Dec run."""
    _, _, inputs, _ = forms_run(PRIME, "--repeats", "1")
    recorded = [json.loads(x) for x in (PRIME / "runs" / "2026-12-19-1201" / "steps.jsonl").read_text().splitlines()]
    real = {s["input"] for s in recorded if s["op"] == "solve" and s["arm"] == "none" and s["task"] == "wrong"}
    assert len(real) == 1, "the recorded calls of arm none on task wrong differ"
    (want,) = real
    assert want.endswith(read_trial((PRIME / "trial.yaml").read_text(), "x").tasks[0].prompt)
    assert want in inputs["none"], "no solver input built today for arm none equals the recorded one"


def test_arm_form_is_read_from_trial_yaml() -> None:
    text = (FORMS / "trial.yaml").read_text()
    t = read_trial(text, "forms/trial.yaml")
    forms = {a.id: a.form for a in t.arms}
    assert forms["none"] is None and forms["talk"] == TextForm() and forms["bare"] == JsonForm() and forms["seven"] == JsonForm(example=7)
    try:
        read_trial(text.replace("form: {kind: text}", "form: {kind: prose}"), "forms/trial.yaml")
    except SystemExit as e:
        assert "forms/trial.yaml" in str(e)
    else:
        raise AssertionError("kind: prose accepted")
    _, _, _, copy = forms_run(FORMS)
    assert read_trial(copy, "copy").arms == t.arms


def test_text_form_input_is_arm_and_task_only() -> None:
    t = read_trial((FORMS / "trial.yaml").read_text(), "x")
    _, _, inputs, _ = forms_run(FORMS)
    want = "\n\n".join(["Think aloud.", t.tasks[0].prompt, "Answer now."])
    assert inputs["talk"] and all(x == want for x in inputs["talk"]), inputs["talk"][:1]
    assert "JSON" not in want and "schema" not in want.lower()


def text_calls(reply: str) -> list[dict[str, object]]:
    with unittest.mock.patch.object(runner, "dry_solve", lambda *a, **k: reply):
        calls, _, _, _ = forms_run(FORMS)
    got = [c for c in calls if c["arm"] == "talk"]
    assert got
    return got


def test_text_form_reads_the_labelled_line() -> None:
    for c in text_calls("thinking\nCOUNT: 7"):
        assert c.get("value") == 7 and "error" not in c, c
    for reply in ("thinking, no label", "thinking\nCOUNT: 11"):
        for c in text_calls(reply):
            assert c.get("value") is None and "error" not in c, c


def test_text_form_reply_kept_word_for_word() -> None:
    reply = "thinking\nCOUNT: 7"
    for c in text_calls(reply):
        assert c.get("reply") == reply, c


def test_json_form_without_example() -> None:
    _, _, inputs, _ = forms_run(FORMS)
    assert inputs["bare"]
    for t in inputs["bare"]:
        assert "JSON Schema of the reply" in t and "One JSON value of the shape above" in t
        assert "One valid reply" not in t and '"value": 4' not in t and '"value": 7' not in t and REASON not in t


def test_json_form_with_given_example() -> None:
    _, _, inputs, _ = forms_run(FORMS)
    assert inputs["seven"]
    for t in inputs["seven"]:
        assert '"value": 7' in t and REASON in t and '"value": 4' not in t


def test_dry_run_covers_each_form() -> None:
    calls, md, _, _ = forms_run(FORMS)
    assert {c["arm"] for c in calls} == {"none", "talk", "bare", "seven"} and md.startswith("# ")
    assert not [c for c in calls if "error" in c], [c for c in calls if "error" in c]
    assert [c for c in calls if c["arm"] == "talk"] and all(c["value"] in dry_replies.DRY for c in calls if c["arm"] == "talk")


def test_arms_mixed_in_time() -> None:
    import datetime
    with unittest.mock.patch.object(runner, "now_et", lambda: datetime.datetime(2026, 12, 19, 10, 0)):
        a, _, _, _ = forms_run(PRIME, "--repeats", "3")
        b, _, _, _ = forms_run(PRIME, "--repeats", "3")
    order = [(c["task"], c["arm"], c["repeat"]) for c in a]
    assert order == [(c["task"], c["arm"], c["repeat"]) for c in b]
    assert sum(1 for x, y in zip(a, a[1:]) if x["arm"] != y["arm"]) > 12


def run_all(items: Iterable[tuple[str, Callable[[], None]]]) -> int:
    """Run each test and print its line; the number that failed. A test that exits the process (a settings file refused with SystemExit) is a failed test, and the tests after it still run."""
    failed = 0
    for name, fn in items:
        try:
            fn()
            print("ok  ", name)
        except (Exception, SystemExit) as e:
            failed += 1
            print("FAIL", name, "-", e)
    return failed


FORM_ANSWERS = '''answers:
  "yes": "The form moves the number: {pct} higher with a sample of 7 than with none"
  "unclear": "The form may move the number, but the {pct} gap could be chance"
  "no": "The form does not move the number"
yes_is: higher
main:
  - {task: count, arm: seven, against: none}
'''


def no_interpret_report(folder: pathlib.Path, answers: bool = False) -> str:
    """The report of a dry run with the interpret step left out; with `answers`, of the folder's trial.yaml plus a question's possible answers and the comparison that decides."""
    with tempfile.TemporaryDirectory() as tmp:
        if answers:
            (pathlib.Path(tmp) / "trial.yaml").write_text((folder / "trial.yaml").read_text() + FORM_ANSWERS)
            folder = pathlib.Path(tmp)
        return dry(folder, "--repeats", "3", "--no-interpret")[1]


def test_report_without_interpretation_of_a_trial_with_forms_says_how_the_answer_was_asked() -> None:
    md = no_interpret_report(FORMS)
    assert "differ in the text placed before the question and in how the answer is asked for." in md and "differ only in" not in md
    assert "| Version | Text placed before the question | How the answer is asked |" in md
    for arm, how in (("No form", "the form, sample answer 4"), ("Free text", "free text"), ("JSON, no example", "the form, no sample answer"), ("JSON, example 7", "the form, sample answer 7")):
        assert re.search(rf"^\| {arm} \|.*\| {how} \|$", md, re.M), arm
    assert "tools/report.py" not in md and "ops/trial/report" in md


def test_report_without_interpretation_with_answers_is_headed_by_the_authors_sentence() -> None:
    head, _, rest = no_interpret_report(FORMS, answers=True).partition("\n")
    answers = read_trial((FORMS / "trial.yaml").read_text() + FORM_ANSWERS, "x").answers
    assert answers is not None
    sentences = [re.escape(s).replace(r"\{pct\}", r"\d+%") for s in (answers.yes, answers.no, answers.unclear)]
    assert any(re.fullmatch(s, head.removeprefix("# DRY RUN, canned replies: ")) for s in sentences), head
    assert "**Answer:" not in rest and "**The question.** Does the form of the answer change the number?" in rest


def test_report_without_interpretation_of_a_trial_without_forms_is_unchanged() -> None:
    md = no_interpret_report(PRIME)
    assert "The versions differ only in the text placed before the question." in md and "| Version | Text placed before the question |\n" in md
    assert "How the answer is asked" not in md


if __name__ == "__main__":
    sys.exit(1 if run_all(tests()) else 0)
