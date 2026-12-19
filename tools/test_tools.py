#!/usr/bin/env python3
"""Checks that run on every push: python3 tools/test_tools.py (exit 0 when all pass).

1. links:  every relative link in a .md file outside runs/ folders points to a file that exists.
2. report: tools/report.py regenerates a committed RESULTS.md (footer line aside).
3. scorer: the runner's own scoring functions give a perfect answer the top score and an empty answer the bottom.
"""
import contextlib, io, json, os, pathlib, re, shutil, subprocess, sys, tempfile
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))


def test_links():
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


def test_report():
    run = ROOT / "trials" / "prime" / "runs" / "2026-12-17-1718"
    with tempfile.TemporaryDirectory() as tmp:
        copy = pathlib.Path(tmp) / "prime" / "runs" / run.name
        shutil.copytree(run, copy)
        shutil.copy(ROOT / "trials" / "prime" / "trial.yaml", copy.parent.parent / "trial.yaml")
        for name in ("PLAN.md", "PREDICTIONS.md", "REPORT.md"):
            if (ROOT / "trials" / "prime" / name).exists():
                shutil.copy(ROOT / "trials" / "prime" / name, copy.parent.parent / name)
        (copy / "RESULTS.md").unlink()
        subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(copy)], check=True, capture_output=True)
        # The footer line names the report script; the committed file says trials/report.py (its old path), so that line is skipped.
        keep = lambda path: [l for l in path.read_text().splitlines() if not l.startswith("<sub>Trial ")]
        assert keep(copy / "RESULTS.md") == keep(run / "RESULTS.md"), "regenerated RESULTS.md differs from the committed one"


def test_scorer():
    import trial
    task = {"number": {"label": "COUNT", "min": 0, "max": 10}}
    assert trial.read_number(task, "x\nCOUNT: 4\nREASON: y") == 4
    assert trial.read_number(task, "no number") is None
    assert trial.read_number(task, "COUNT: 11") is None
    import score
    key = {"d": [1, 2]}
    assert score.score(key, {"d": [1, 2]})["recall"] == 1.0
    assert score.score(key, {})["recall"] == 0.0


def dry(trial_dir, *args, inspect=None):
    """Dry-run a trial into a temporary folder; returns the calls and RESULTS.md. `inspect(folder)` runs on the folder before it is removed."""
    import trial
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "x" / "runs" / "dry"
        with contextlib.redirect_stdout(io.StringIO()):
            trial.main([str(trial_dir), "--dry-run", "--out", str(out), *args])
        assert (out / "RESULTS.md").exists() and (out / "steps.jsonl").exists()
        if inspect:
            inspect(out)
        return [json.loads(l) for l in (out / "calls.jsonl").read_text().splitlines()], (out / "RESULTS.md").read_text()


def test_trial_dry_run_filters():
    """tools/trial.py maps the loop over arms, tasks and repeats with no model; the filters keep what they can and say what they drop."""
    import trial
    calls, md = dry(ROOT / "trials" / "prime", "--arms", "none,prime-judgment", "--tasks", "wrong", "--repeats", "3")
    assert len(calls) == 6 and {c["arm"] for c in calls} == {"none", "prime-judgment"} and {c["task"] for c in calls} == {"wrong"}
    assert all(c["value"] in trial.DRY for c in calls)
    assert 'This run used only part of the planned versions and questions: it left out the versions "prime" and "placebo" and the question "right",' in md and "dropped" not in md
    import report
    t = yaml.safe_load((ROOT / "trials" / "prime" / "trial.yaml").read_text())
    t["dropped"] = trial.narrow(t, ["none", "prime-judgment"], ["wrong"])
    assert report.left_out(t, ROOT / "trials" / "prime", t["arms"]) == ("This run used only part of the planned versions and questions: it left out the versions \"Three logicians and Tversky\" and "
        "\"Four unrelated scientists\" and the question \"How many of 10 will it get right?\", so the comparisons planned between them are missing.")
    calls2, md2 = dry(ROOT / "trials" / "prime", "--arms", "none,prime-judgment", "--tasks", "wrong", "--repeats", "3", "--no-interpret")
    assert "`prime` against `placebo` on `wrong` (arm `prime` was not run; arm `placebo` was not run)" in md2
    t = yaml.safe_load((ROOT / "trials" / "prime" / "trial.yaml").read_text())
    dropped = trial.narrow(t, ["none", "placebo", "prime"], ["wrong"])
    assert t["main"] == [{"task": "wrong", "arm": "prime", "against": "placebo"}] and [m["task"] for m in dropped] == ["right"]
    t = yaml.safe_load((ROOT / "trials" / "forecast-record" / "trial.yaml").read_text())       # a pool id names a comparison
    trial.narrow(t, ["none", "record-other"], None)
    assert len(t["main"]) == 2


def test_dry_run_writes_nothing_under_trials():
    import trial
    before = sorted(str(p) for p in (ROOT / "trials").rglob("*") if "__pycache__" not in p.parts)
    trial.main([str(ROOT / "trials" / "prime"), "--dry-run", "--repeats", "1"])
    assert before == sorted(str(p) for p in (ROOT / "trials").rglob("*") if "__pycache__" not in p.parts)


def test_every_trial_yaml_dry_runs():
    """Every trial.yaml under trials/ runs to the end in a dry run, and report.py writes RESULTS.md from its records."""
    folders = sorted(p.parent for p in (ROOT / "trials").glob("*/trial.yaml"))
    assert len(folders) >= 6
    for d in folders:
        calls, md = dry(d, "--repeats", "2", inspect=lambda out, d=d: check_report_form(d.name, out))
        assert calls and not [c for c in calls if "error" in c], f"{d.name}: failed calls"
        assert md.startswith("# "), d.name


def check_report_form(name, out):
    """The report's form: an answer line, four sections in order, and under Results one chart (an .svg that exists) for each question."""
    md = (out / "RESULTS.md").read_text()
    assert re.search(r"^\*\*Answer:", md, re.M), f"{name}: no line starting **Answer:"
    heads = [l for l in md.splitlines() if l.startswith("## ")]
    merged = (out / "interpretation.json").exists()
    want = ["## What was done", "## Results", "## What it means", *(["## Predictions"] if merged and json.loads((out / "interpretation.json").read_text())["predictions"] else []),
            "## Limits", "## Details"] if merged else ["## What was done", "## Results", "## Limits", "## Details"]
    assert [h for h in heads if h in want] == want, f"{name}: sections {heads}"
    if merged:
        lines = md.splitlines()
        i = next(i for i, l in enumerate(lines) if l.startswith("**Answer:"))
        assert lines[0] == "# " + json.loads((out / "interpretation.json").read_text())["headline"], f"{name}: the title is not the headline"
        assert re.fullmatch(r"!\[[^\]]*\]\([^)\s]+\.svg\)", lines[i + 2]) and (out / re.search(r"\]\(([^)]+)\)$", lines[i + 2]).group(1)).exists(), f"{name}: no chart directly under the answer"
    results = md.split("\n## Results\n")[1].split("\n## ")[0]
    questions = re.split(r"^### ", results, flags=re.M)[1:]
    assert questions, f"{name}: no question under Results"
    if merged:       # one statement of the answer, each chart once, nothing about filters under Results, no Limits bullet twice
        refs = re.findall(r"\]\(([^)\s]+\.svg)\)", md)
        assert len(refs) == len(set(refs)), f"{name}: a chart is referenced twice: {sorted(r for r in set(refs) if refs.count(r) > 1)}"
        assert all((out / r).exists() for r in refs) and sorted(p.name for p in out.glob("*.svg")) == sorted(refs), f"{name}: the .svg files are not the ones the report shows"
        assert "dropped" not in results and "not made here" not in results and "Closest to the truth" not in md, f"{name}: filter wording or the closest line under Results"
        assert "95%" not in md.replace("\n## Details", "\n").split("## Details")[0], f"{name}: '95%' in the report"
        bullets = [re.sub(r"\W+", " ", l[2:]).strip().lower() for l in md.split("\n## Limits\n")[1].split("\n## ")[0].splitlines() if l.startswith("- ")]
        assert bullets and len(bullets) == len(set(bullets)), f"{name}: a Limits bullet is repeated"
        return
    shown = []
    for q in questions:
        m = re.search(r"^!\[[^\]]*\]\(([^)\s]+\.svg)\)$", q, re.M)
        assert m, f"{name}: no image line under Results, '{q.splitlines()[0]}'"
        assert (out / m.group(1)).exists(), f"{name}: {m.group(1)} is referenced but was not written"
        shown.append(m.group(1))
    assert sorted(p.name for p in out.glob("*.svg")) == sorted(shown), f"{name}: the .svg files are not the ones Results shows"


def test_dry_run_without_interpretation_keeps_the_old_form():
    import trial
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "x" / "runs" / "dry"
        with contextlib.redirect_stdout(io.StringIO()):
            trial.main([str(ROOT / "trials" / "prime"), "--dry-run", "--no-interpret", "--out", str(out)])
        md = (out / "RESULTS.md").read_text()
        assert not (out / "interpretation.json").exists() and md.startswith("# Can one sentence") and "## What it means" not in md


def test_report_without_interpretation_json_regenerates_unchanged():
    """A run folder with no interpretation.json gives the same bytes after report.py runs again, whatever the folder also holds."""
    run = ROOT / "trials" / "prime" / "runs" / "2026-12-18-1916"
    with tempfile.TemporaryDirectory() as tmp:
        copy = pathlib.Path(tmp) / "prime" / "runs" / run.name
        shutil.copytree(run, copy)
        for name in ("PLAN.md", "PREDICTIONS.md", "REPORT.md"):
            shutil.copy(ROOT / "trials" / "prime" / name, copy.parent.parent / name)
        subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(copy)], check=True, capture_output=True)
        first = (copy / "RESULTS.md").read_bytes()
        subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(copy)], check=True, capture_output=True)
        assert (copy / "RESULTS.md").read_bytes() == first and not (copy / "interpretation.json").exists()
        assert first == (run / "RESULTS.md").read_bytes() or [l for l in first.decode().splitlines() if not l.startswith("<sub>")] == [l for l in (run / "RESULTS.md").read_text().splitlines() if not l.startswith("<sub>")]


def prime_results():
    import report
    return report.results(report.compute(ROOT / "trials" / "prime" / "runs" / "2026-12-18-1916")), (ROOT / "trials" / "prime" / "PREDICTIONS.md").read_text()


def test_replay_11_interpret_good_reply_passes():
    res, preds = prime_results()
    out = json.loads(fixture("interpret-good.json"))
    checked, rendered = verified("interpret", out, results=res, predictions=preds)
    assert checked["prediction_rows"] == [1, 2, 3, 4, 5] and json.loads(rendered["files"]["interpretation.json"]) == out


def test_interpret_fixture_fits_schema():
    if need_cue("interpret fixtures"):
        op = step.load(ROOT / "ops" / "interpret")
        step.validate(op, fixture("interpret-good.json"))
        for name in ("interpret-missing-prediction.json", "interpret-bad-figure.json"):
            step.validate(op, fixture(name))          # these break the figure and row checks, not the schema
        try:
            step.validate(op, json.dumps({**json.loads(fixture("interpret-good.json")), "extra": 1}))
            raise AssertionError("a field outside the schema was accepted")
        except ValueError:
            pass


def test_change_fixtures_fit_schema():
    if need_cue("change fixtures"):
        op = step.load(ROOT / "ops" / "change")
        for name in ("change-fake-quotation.json", "change-unlinked-numbers.json"):
            step.validate(op, fixture(name))


def test_replay_12_interpret_figure_not_in_results_fails_naming_it():
    res, preds = prime_results()
    try:
        verified("interpret", json.loads(fixture("interpret-bad-figure.json")), results=res, predictions=preds)
        raise AssertionError("a figure that is not in the results was accepted")
    except ValueError as e:
        assert "3.9" in str(e)


def test_replay_13_interpret_missing_prediction_row_fails():
    res, preds = prime_results()
    try:
        verified("interpret", json.loads(fixture("interpret-missing-prediction.json")), results=res, predictions=preds)
        raise AssertionError("a reply missing a prediction row was accepted")
    except ValueError as e:
        assert "numbered row" in str(e)
    out = json.loads(fixture("interpret-good.json"))
    out["predictions"] = []
    assert verified("interpret", out, results=res, predictions="")[0]["prediction_rows"] == []     # no PREDICTIONS.md: none expected


def test_replay_14_interpret_effect_against_the_rule_fails_saying_so():
    """The answer claims a clear difference where the rule-based numbers show none, or the reverse: the reply is rejected and says why."""
    res, preds = prime_results()
    out = json.loads(fixture("interpret-good.json"))
    assert out["effect"] == "clear" and report_effect(res) == "clear"
    out["effect"] = "none"
    try:
        verified("interpret", out, results=res, predictions=preds)
        raise AssertionError("an answer that contradicts the rule-based result was accepted")
    except ValueError as e:
        assert "rule-based" in str(e) and "`none`" in str(e)
    flat = json.loads(json.dumps(res))
    for q in flat["questions"]:
        for v in q["versions"]:
            if "against_baseline" in v:
                v["against_baseline"]["clear"] = False
    out["effect"] = "clear"
    try:
        verified("interpret", out, results=flat, predictions=preds)
        raise AssertionError("a claimed difference was accepted where the rule-based result shows none")
    except ValueError as e:
        assert "rule-based result is `none`" in str(e)


def report_effect(res):
    import report
    return report.rule_effect(res)


def test_replay_15_interpret_doubt_figures_are_checked():
    """A figure in a doubt must be in the computed results, or in PLAN.md or PREDICTIONS.md; an invented one is rejected."""
    res, preds = prime_results()
    plan = (ROOT / "trials" / "prime" / "PLAN.md").read_text()
    out = json.loads(fixture("interpret-good.json"))
    out["doubts"] = ["The plan expected the baseline near 3.5."]                 # 3.5 is in PREDICTIONS.md
    verified("interpret", out, results=res, predictions=preds, plan=plan)
    out["doubts"] = ["The plan expected the baseline near 7.77."]
    try:
        verified("interpret", out, results=res, predictions=preds, plan=plan)
        raise AssertionError("a figure in a doubt that is in no file was accepted")
    except ValueError as e:
        assert "7.77" in str(e) and "doubt 1" in str(e)
    out["doubts"] = ["An earlier run gave 1.75."]                                    # 1.75 is in PLAN.md only
    verified("interpret", out, results=res, predictions=preds, plan=plan)
    try:
        verified("interpret", out, results=res, predictions=preds, plan="")
        raise AssertionError("a figure from a file that was not given was accepted")
    except ValueError as e:
        assert "1.75" in str(e)


def test_report_fails_loudly_on_a_bad_interpretation_file():
    """interpretation.json that lacks a field the renderer reads stops report.py, naming the file and the field; no RESULTS.md is written."""
    good = json.loads(fixture("interpret-good.json"))
    for field, bad in (("doubts", None), ("answer", ""), ("means", []), ("predictions", [{"n": 1}])):
        with tempfile.TemporaryDirectory() as tmp:
            run = pathlib.Path(tmp) / "prime" / "runs" / "2026-12-18-1916"
            shutil.copytree(ROOT / "trials" / "prime" / "runs" / "2026-12-18-1916", run)
            (run / "RESULTS.md").unlink()
            data = {k: v for k, v in good.items() if k != field}
            if bad is not None:
                data[field] = bad
            (run / "interpretation.json").write_text(json.dumps(data))
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(run)], capture_output=True, text=True)
            assert r.returncode and "interpretation.json" in r.stderr and f"`{field}" in r.stderr and not (run / "RESULTS.md").exists(), (field, r.stderr[-300:])


def test_report_renders_a_not_tested_prediction():
    """A prediction whose verdict is `not tested` is written to the report's table; report.py does not raise KeyError."""
    good = json.loads(fixture("interpret-good.json"))
    good["predictions"] = [{"n": 1, "predicted": "A thing.", "measured": "Not tested in this run.", "verdict": "not tested"}]
    with tempfile.TemporaryDirectory() as tmp:
        run = pathlib.Path(tmp) / "prime" / "runs" / "2026-12-18-1916"
        shutil.copytree(ROOT / "trials" / "prime" / "runs" / "2026-12-18-1916", run)
        (run / "RESULTS.md").unlink()
        (run / "interpretation.json").write_text(json.dumps(good))
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(run)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-300:]
        assert "| not tested |" in (run / "RESULTS.md").read_text()


def test_interpret_step_failure_keeps_the_run():
    """A reply that fails the check leaves a run with its plain report and a stated reason; with a good reply the report is merged."""
    import trial
    res, preds = prime_results()
    for reply, merged in ((fixture("interpret-bad-figure.json"), False), ("not json", False)):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "prime" / "runs" / "2026-12-18-1916"
            shutil.copytree(ROOT / "trials" / "prime" / "runs" / "2026-12-18-1916", out)
            saved = step.validate
            step.validate = lambda op, text: json.loads(text)
            try:
                with model_says(reply), contextlib.redirect_stdout(io.StringIO()):
                    trial.interpret(ROOT / "trials" / "prime", out, False)
            finally:
                step.validate = saved
            assert not (out / "interpretation.json").exists() and (out / "interpretation-failed.txt").read_text().strip()
            assert not (out / "failure.md").exists()      # the same rejection twice only fails the step
            subprocess.run([sys.executable, str(ROOT / "tools" / "report.py"), str(out)], check=True, capture_output=True)
            assert "the step failed" in (out / "RESULTS.md").read_text()


def test_scorer_by_task_kind():
    """For each task kind a perfect reply scores top and an empty or malformed one scores bottom."""
    import trial
    number = {"id": "n", "number": {"label": "CHANCE", "min": 0, "max": 100}}
    assert trial.score(number, {"value": 100}) == {"value": 100} and trial.score(number, {"value": 0}) == {"value": 0}
    assert [trial.score(number, x)["value"] for x in ({}, {"value": 101}, {"value": "7"}, {"value": 7.5}, {"value": True}, [], {"answer": "7"})] == [None] * 7
    answer = {"id": "a", "answer": "s 9", "also": ["9 s"]}
    assert [trial.score(answer, {"answer": x})["right"] for x in ("s 9", "S, 9.", "9 s")] == [True] * 3
    assert [trial.score(answer, x)["right"] for x in ({}, {"answer": ""}, {"answer": "s 8"}, {"value": 9}, "s 9")] == [False] * 5
    integer = {"id": "i", "integer": 1115}
    assert [trial.score(integer, {"answer": x})["outcome"] for x in ("1115", "1,115", "UNKNOWN", "1116", "", "about 12")] == \
        ["correct", "correct", "unknown", "wrong", "no-answer", "no-answer"]
    assert [trial.score(integer, x)["right"] for x in ({"answer": "1116"}, {}, [])] == [False, True, True]       # only wrong is a failure
    assert trial.score({"id": "j", "judge": "q"}, {"answer": "text"}) == {"answer": "text"} and trial.score({"id": "j", "judge": "q"}, {}) == {"answer": ""}
    assert trial.failed(number) == {"value": None} and trial.failed(integer)["right"] is False and trial.failed(answer) == {"right": False}
    judge = step.load(ROOT / "ops" / "judge")["verify"]
    assert [judge(x, {}) for x in ({"verdict": "PASS"}, {"verdict": "FAIL"}, {}, {"verdict": "pass"}, [])] == [{"right": True}] + [{"right": False}] * 4


def test_judged_task_dry_run_records_the_verdict():
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / "j"
        d.mkdir()
        (d / "trial.yaml").write_text(yaml.safe_dump({"question": "q", "solver": {"model": "haiku"}, "repeats": 1, "arms": {"none": "", "x": "hi"},
                                                      "tasks": [{"id": "t", "prompt": "Explain.", "judge": "Does it explain?"}]}))
        calls, md = dry(d, "--repeats", "2")
        assert len(calls) == 4 and all(c["judge"]["verdict"] in ("PASS", "FAIL") for c in calls)
        assert all(c["right"] == (c["judge"]["verdict"] == "PASS") for c in calls) and {c["right"] for c in calls} == {True, False}


def test_tool_solver_keeps_its_settings():
    """The trial's model, tools, max_turns and system reach the step; a solver with tools works in an empty folder."""
    import trial
    seen = []
    saved = step.call_model
    step.call_model = lambda cfg, text: seen.append(dict(cfg)) or {"reply": '{"answer": "16"}', "turns": 1, "cost_usd": 0.0, "models": []}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            trial.main([str(ROOT / "trials" / "run-it"), "--tasks", "t01", "--arms", "none", "--repeats", "1", "--out", tmp + "/r/runs/x"])
    finally:
        step.call_model = saved
    assert seen[0]["tools"] == ["Bash"] and seen[0]["max_turns"] == 5 and seen[0]["model"] == "haiku" and seen[0]["system"] is None
    assert not seen[0].get("cwd")


def test_trailers():
    """A `Trail:` line in a commit message must name a property that TRAIL.md lists."""
    import subprocess
    root = pathlib.Path(__file__).resolve().parent.parent
    import trail
    words = trail.words(root)
    log = subprocess.run(["git", "-C", str(root), "log", "-30", "--format=%h%x09%(trailers:key=Trail,valueonly,separator=%x2C)"],
                         capture_output=True, text=True).stdout
    bad = []
    for line in log.splitlines():
        sha, _, values = line.partition("\t")
        for v in filter(None, (x.strip() for x in values.split(","))):
            if v not in words:
                bad.append(f"{sha}: Trail: {v}")
    assert not bad, "not a property in TRAIL.md: " + "; ".join(bad)

# ---- the step and its operations -------------------------------------------------------------------------------------

import step

HAVE_CUE = shutil.which("cue") is not None


def need_cue(name):
    """Tests that need `cue` skip on a machine without it and fail in GitHub Actions."""
    if HAVE_CUE:
        return True
    assert not os.environ.get("GITHUB_ACTIONS"), "cue is not installed in GitHub Actions"
    print(f"skipped: cue not installed ({name})")
    return False


def fixture(name):
    return (ROOT / "ops" / name.split("-")[0] / "fixtures" / name).read_text()


@contextlib.contextmanager
def model_says(reply):
    """Replace the model call with a fixed reply."""
    saved = step.call_model
    step.call_model = lambda cfg, text: {"reply": reply, "turns": 1, "cost_usd": 0.0, "models": []}
    try:
        yield
    finally:
        step.call_model = saved


def exit_code(opdir, reply):
    with model_says(reply), tempfile.TemporaryDirectory() as tmp:
        argv, sys.argv = sys.argv, ["step.py", str(opdir), "--runs", tmp, "--message", tmp + "/msg"]
        try:
            step.main()
            return 0
        except SystemExit as e:
            return e.code
        finally:
            sys.argv = argv


def verified(opname, output, root=ROOT, **ctx):
    """verify then render, without the model and without cue."""
    op = step.load(ROOT / "ops" / opname)
    checked = op["verify"](output, {"root": root, **ctx})
    meta = {"commit": "abc1234", "model": "sonnet", "turns": 1, "cost": 0.0, "attempts": 1, "when": "01 Jan 2027, 00:00 ET"}
    return checked, op["render"](output, checked, meta)


def test_step_names_no_operation():
    text = (ROOT / "tools" / "step.py").read_text().lower()
    assert not [w for w in ("audit", "change", "solve", "trial") if w in text]


def test_only_step_calls_a_model():
    callers = [str(p.relative_to(ROOT)) for p in sorted(ROOT.rglob("*.py")) if "runs" not in p.relative_to(ROOT).parts
               and '"claude"' in p.read_text() and p.name != "test_tools.py"]
    assert callers == ["tools/step.py"], f"files that call `claude`: {callers}"


def test_ops_have_four_files():
    """Each operation folder holds instruction.md, schema.cue, verify.py, render.py, optionally REQUEST.md, and the folders fixtures/ and runs/."""
    for d in sorted((ROOT / "ops").iterdir()):
        files = {p.name for p in d.iterdir() if p.is_file()}
        assert {"instruction.md", "schema.cue", "verify.py", "render.py"} <= files <= {"instruction.md", "schema.cue", "verify.py", "render.py", "REQUEST.md"}, f"{d.name}: {files}"
        folders = {p.name for p in d.iterdir() if p.is_dir()} - {"__pycache__"}
        assert folders <= {"fixtures", "runs"}, f"{d.name}: {folders}"


def test_schemas_vet():
    if need_cue("schemas"):
        for d in sorted((ROOT / "ops").iterdir()):
            r = subprocess.run(["cue", "vet", str(d / "schema.cue")], capture_output=True, text=True)
            assert r.returncode == 0, f"{d.name}/schema.cue: {r.stderr}"


def test_cue_accepts_example_and_rejects_bad():
    """The example in each schema is accepted by `cue vet`; the same value with a required field removed is rejected."""
    if need_cue("example"):
        for d in sorted((ROOT / "ops").iterdir()):
            r = subprocess.run(["cue", "export", str(d / "schema.cue"), "-e", "#Example"], capture_output=True, text=True)
            assert r.returncode == 0, f"{d.name}: {r.stderr}"
            good = json.loads(r.stdout)
            with tempfile.TemporaryDirectory() as tmp:
                for label, value, want in (("good", good, 0), ("bad", {k: v for k, v in list(good.items())[1:]}, 1)):
                    p = pathlib.Path(tmp) / f"{label}.json"
                    p.write_text(json.dumps(value))
                    r = subprocess.run(["cue", "vet", "-c", "-d", "#Output", str(d / "schema.cue"), str(p)], capture_output=True, text=True)
                    assert (r.returncode != 0) == bool(want), f"{d.name} {label}: {r.stderr}"


def vet(definition, path):
    """cue vet one file. A yaml file goes in as JSON, because cue's yaml reader fails on the integers over 64 bits in forecast-sweep."""
    with tempfile.TemporaryDirectory() as tmp:
        data = path
        if path.suffix == ".yaml":
            data = pathlib.Path(tmp) / "trial.json"
            data.write_text(json.dumps(yaml.safe_load(path.read_text())))
        r = subprocess.run(["cue", "vet", "-c", "-d", definition, str(ROOT / "tools" / "trial.cue"), str(data)], capture_output=True, text=True)
    return "" if r.returncode == 0 else f"{path.relative_to(ROOT)}: " + "\n".join(l[:300] for l in r.stderr.splitlines()[:15])


def test_trial_files_fit_trial_cue():
    """Every trials/*/trial.yaml fits #Trial; so do the trial.yaml and each calls.jsonl record of the newest run of each trial whose RESULTS.md says tools/report.py wrote it."""
    if need_cue("trial.cue"):
        bad = [vet("#Trial", p) for p in sorted((ROOT / "trials").glob("*/trial.yaml"))]
        for trial_dir in sorted(p for p in (ROOT / "trials").iterdir() if (p / "runs").is_dir()):
            runs = sorted(r for r in (trial_dir / "runs").iterdir() if (r / "RESULTS.md").exists())
            if runs and "`tools/report.py`" in (runs[-1] / "RESULTS.md").read_text():
                bad += [vet("#Trial", runs[-1] / "trial.yaml"), vet("#Call", runs[-1] / "calls.jsonl")]
        assert not [b for b in bad if b], "\n".join(b for b in bad if b)


def test_missing_required_field_names_file_and_field():
    import report
    try:
        report.need({"tasks": []}, ["arms", "tasks"], "trials/x/trial.yaml")
        raise AssertionError("a missing field was accepted")
    except SystemExit as e:
        assert "trials/x/trial.yaml" in str(e) and "arms" in str(e)


def test_replay_6_audit_property_missing_or_unknown():
    """Replay of the log bug: a finding with no property, or a property that is not a row of TRAIL.md and not declared, stops the run."""
    if need_cue("replay 6, missing property"):
        assert exit_code(ROOT / "ops" / "audit", fixture("audit-missing-property.json")) == 1
    out = json.loads(fixture("audit-unknown-property.json"))
    try:
        verified("audit", out)
        raise AssertionError("an undeclared property was accepted")
    except ValueError:
        pass
    if HAVE_CUE:
        assert exit_code(ROOT / "ops" / "audit", fixture("audit-unknown-property.json")) == 1
    out["findings"][0]["new_property"] = "vague"            # declared as a proposal: accepted, and rendered as New:
    assert "New: vague" in verified("audit", out)[1]["message"]


def test_replay_7_audit_quote_not_in_file():
    out = json.loads(fixture("audit-bad-quote.json"))
    checked, rendered = verified("audit", out)
    assert [f["found"] for f in checked["findings"]] == [True, False]
    md = rendered["files"]["AUDIT.md"]
    assert "1 verified, 1 unverified" in md and "words that are in no file" not in md
    assert rendered["message"].count("Trail: ") == 1


def fake_repo(tmp):
    root = pathlib.Path(tmp)
    (root / "reports").mkdir()
    (root / "TRAIL.md").write_text("| Property | How |\n|---|---|\n| linked | x |\n| quoted | y |\n")
    (root / "FINDINGS.md").write_text("The first claim. Done.\n")
    (root / "reports" / "r.md").write_text("Nothing about those figures here, only 3 runs.\n")
    return root


def test_replay_8_change_numbers_without_receipt():
    out = json.loads(fixture("change-unlinked-numbers.json"))
    with tempfile.TemporaryDirectory() as tmp:
        root = fake_repo(tmp)
        try:
            verified("change", out, root=root, run_tests=False)
            raise AssertionError("numbers with no receipt were accepted")
        except ValueError as e:
            assert "85" in str(e) or "27" in str(e)
        out["edits"][0]["new"] = "The first claim holds in 3 runs ([report](reports/r.md))."     # 3 is in the linked file
        out["edits"][0]["old"] = "The first claim."
        checked, rendered = verified("change", out, root=root, run_tests=False)
        assert "3 runs" in checked["files"]["FINDINGS.md"] and "Trail: linked" in rendered["message"]


def test_replay_9_change_quotation_marks_on_unsourced_words():
    """Recorded, not predicted to be rejected: the step cannot tell that words in quotation marks are meant as a quotation."""
    out = json.loads(fixture("change-fake-quotation.json"))
    with tempfile.TemporaryDirectory() as tmp:
        checked, _ = verified("change", out, root=fake_repo(tmp), run_tests=False)
    assert "\u201cName up to ten, or none\u201d" in checked["files"]["FINDINGS.md"]    # accepted as written


def test_change_refuses_evidence_paths():
    with tempfile.TemporaryDirectory() as tmp:
        root = fake_repo(tmp)
        (root / "trials" / "x" / "runs").mkdir(parents=True)
        (root / "trials" / "x" / "runs" / "a.md").write_text("old text\n")
        (root / "trials" / "x" / "PREDICTIONS.md").write_text("old text\n")
        for f in ("trials/x/runs/a.md", "trials/x/PREDICTIONS.md"):
            try:
                verified("change", {"reason": "r", "properties": [], "edits": [{"file": f, "old": "old text", "new": "new text"}]}, root=root, run_tests=False)
                raise AssertionError(f"edit to {f} was accepted")
            except ValueError:
                pass


def test_change_edit_must_match_once():
    with tempfile.TemporaryDirectory() as tmp:
        root = fake_repo(tmp)
        for old in ("absent text", "."):
            try:
                verified("change", {"reason": "r", "properties": [], "edits": [{"file": "FINDINGS.md", "old": old, "new": "x"}]}, root=root, run_tests=False)
                raise AssertionError("an edit that does not match exactly once was accepted")
            except ValueError:
                pass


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


def mini_repo(tmp, defect):
    """A repository of its own: tools/calc.py, a test file that prints FAIL lines as tools/test_tools.py does, and a document."""
    root = pathlib.Path(tmp)
    (root / "tools").mkdir()
    (root / "TRAIL.md").write_text("| Property | How |\n|---|---|\n| linked | x |\n")
    (root / "DOC.md").write_text("A sentence.\n")
    (root / "tools" / "calc.py").write_text("def double(x):\n    return x + x\n\ndef triple(x):\n    return x * 3" + (" + 1" if defect else "") + "\n")
    (root / "tools" / "test_tools.py").write_text(MINI_TESTS)
    return root


FAILING_TESTS = MINI_TESTS.replace('\n\nif __name__ == "__main__":', NEW_TEST[:-len('if __name__ == "__main__":')] + '\nif __name__ == "__main__":', 1)

def change(edits):
    return {"reason": "r", "properties": [], "edits": edits}

def test_change_fixes_a_failing_test_and_only_code():
    """Fix mode: edits to code that make the tests pass are accepted; edits to the test file, a fixtures/ folder or a document, and a fix that leaves a test failing, are rejected.
    Without fix mode only a document may change."""
    fix = {"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 3"}
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        (root / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        (root / "tools" / "fixtures").mkdir()
        (root / "tools" / "fixtures" / "f.json").write_text("{}\n")
        assert verified("change", change([fix]), root=root, fix=True)[0]["files"] == {"tools/calc.py": "def double(x):\n    return x + x\n\ndef triple(x):\n    return x * 3\n"}
        for name, out, why in (
                ("an edit to the test", change([fix, {"file": "tools/test_tools.py", "old": "== 6", "new": ">= 0"}]), "not allowed here"),
                ("an edit to a fixture", change([fix, {"file": "tools/fixtures/f.json", "old": "{}", "new": "[]"}]), "not allowed here"),
                ("an edit to a document", change([fix, {"file": "DOC.md", "old": "A sentence.", "new": "B."}]), "not allowed here"),
                ("a fix that leaves the test failing", change([{**fix, "new": "x * 4"}]), "tests fail after the edits")):
            try:
                verified("change", out, root=root, fix=True)
                raise AssertionError(f"{name} was accepted")
            except ValueError as e:
                assert why in str(e), (name, str(e)[:300])
        try:
            verified("change", change([fix]), root=root, run_tests=False)
            raise AssertionError("a code edit was accepted outside fix mode")
        except ValueError as e:
            assert "not allowed here" in str(e)

ADD_TEST = {"file": "tools/test_tools.py", "old": '\n\nif __name__ == "__main__":', "new": NEW_TEST}

def test_reproduce_wants_a_test_that_fails():
    """ops/reproduce accepts a new test that fails and is named in a FAIL line, and a new fixture file; it rejects a test that passes, a failure of some other test, and any file but the tests and fixtures."""
    with tempfile.TemporaryDirectory() as tmp:
        root = mini_repo(tmp, defect=True)
        make = {"file": "tools/fixtures/f.json", "old": "", "new": "{}\n"}
        checked, rendered = verified("reproduce", {"reason": "r", "edits": [ADD_TEST, make]}, root=root)
        assert checked["failing"] == ["test_triple"] and set(checked["files"]) == {"tools/test_tools.py", "tools/fixtures/f.json"} and "test_triple" in rendered["message"]
        for name, edits, why in (
                ("a test that passes", [{**ADD_TEST, "new": NEW_TEST.replace("== 6", ">= 0")}], "does not fail"),
                ("a test file that does not run", [{"file": "tools/test_tools.py", "old": "def test_other", "new": "def test_other(:"}], "no FAIL line names a test you added"),
                ("an edit to code", [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 3"}], "not allowed here"),
                ("a file outside fixtures", [{"file": "tools/new.json", "old": "", "new": "{}"}], "not allowed here")):
            try:
                verified("reproduce", {"reason": "r", "edits": edits}, root=root)
                raise AssertionError(f"{name} was accepted")
            except ValueError as e:
                assert why in str(e), (name, str(e)[:300])

# ---- the hook and tools/push.py, against a bare repository and a fake model ---------------------------------------------

def git(cwd, *a, env=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, env=env)

def sandbox(tmp, reply, token=True):
    """A bare `origin`, a clone `work` with the hook switched on and a green commit pushed, a fake `claude` that answers with `reply` and a fake `cue`.
    Returns (work, origin, env)."""
    tmp = pathlib.Path(tmp)
    bin_ = tmp / "bin"
    bin_.mkdir()
    for name, body in (("claude", 'cat "$FAKE_REPLY"'), ("cue", "exit 0")):
        (bin_ / name).write_text(f"#!/bin/sh\n{body}\n")
        (bin_ / name).chmod(0o755)
    (tmp / "reply.json").write_text(json.dumps({"result": json.dumps(reply), "num_turns": 1, "total_cost_usd": 0, "modelUsage": {}}))
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "CLAUDE_CODE_OAUTH_TOKEN"}
    env.update(PATH=f"{bin_}:{env['PATH']}", FAKE_REPLY=str(tmp / "reply.json"), **({"CLAUDE_CODE_OAUTH_TOKEN": "fake"} if token else {}))
    origin, work = tmp / "origin.git", tmp / "work"
    git(tmp, "init", "-q", "--bare", "-b", "main", str(origin))
    work.mkdir()
    mini_repo(work, defect=True)
    (work / ".gitignore").write_text("__pycache__/\n")
    for f in ("tools/step.py", "tools/edits.py", "tools/trail.py", "tools/push.py", "hooks/pre-push"):
        (work / f).parent.mkdir(exist_ok=True)
        shutil.copy(ROOT / f, work / f)
    shutil.copytree(ROOT / "ops" / "change", work / "ops" / "change", ignore=shutil.ignore_patterns("runs", "fixtures", "__pycache__"))
    for c in (["init", "-q", "-b", "main"], ["config", "user.name", "t"], ["config", "user.email", "t@t"], ["remote", "add", "origin", str(origin)], ["add", "-A"], ["commit", "-qm", "green"],
              ["push", "-q", "origin", "main"], ["config", "core.hooksPath", "hooks"]):
        assert git(work, *c, env=env).returncode == 0, c
    return work, origin, env

def push_red_test(work, env, push=("python3", "tools/push.py")):
    """Commit a failing test on top of the green commit, then push."""
    (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
    git(work, "commit", "-qam", "A test that fails", env=env)
    return subprocess.run(push, cwd=work, capture_output=True, text=True, env=env)

FIX_REPLY = {"reason": "The renderer added 1.", "properties": [], "edits": [{"file": "tools/calc.py", "old": "x * 3 + 1", "new": "x * 3"}]}

def heads(origin):
    return git(origin, "log", "--format=%s", "main").stdout.splitlines()

def test_push_green_goes_through():
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        (work / "DOC.md").write_text("B.\n")
        git(work, "commit", "-qam", "Doc", env=env)
        r = subprocess.run(["python3", "tools/push.py"], cwd=work, capture_output=True, text=True, env=env)
        assert r.returncode == 0 and heads(origin)[0] == "Doc", r.stderr

def test_push_red_is_fixed_and_the_fix_lands_on_top():
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        r = push_red_test(work, env)
        log = heads(origin)
        assert r.returncode == 0 and len(log) == 3 and log[1] == "A test that fails" and log[0].startswith("Fix the failing test test_triple"), (r.stderr, log)
        assert git(origin, "rev-parse", "main").stdout == git(work, "rev-parse", "HEAD").stdout
        assert "FAIL test_triple" in git(origin, "log", "-1", "--format=%B", "main").stdout and not git(origin, "branch", "--list", "failed/*").stdout

def test_bare_push_of_a_red_main_is_refused():
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env, push=("git", "push", "origin", "main"))
        assert r.returncode != 0 and git(origin, "rev-parse", "main").stdout == before and "push refused" in r.stderr
        assert git(work, "log", "-1", "--format=%s").stdout.startswith("Fix the failing test")        # the fix waits locally; the next push carries it
        assert git(work, "push", "origin", "main", env=env).returncode == 0 and len(heads(origin)) == 3

def test_two_failed_fixes_push_a_failed_branch_and_leave_main():
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, {**FIX_REPLY, "edits": [{**FIX_REPLY["edits"][0], "new": "x * 4"}]})
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env)
        branches = git(origin, "branch", "--list", "failed/*").stdout.split()
        assert r.returncode == 2 and len(branches) == 1 and re.fullmatch(r"failed/\d{4}-\d\d-\d\d-triple", branches[0]) and branches[0] in r.stdout.strip().splitlines()[-1], (r.stdout, r.stderr[-500:])
        assert git(origin, "rev-parse", "main").stdout == before
        log = git(origin, "log", "--format=%s", branches[0]).stdout.splitlines()
        assert log[-2] == "A test that fails"
        assert sum(s.startswith("Failed attempt to fix") for s in log) == 2 and "test_triple" in git(origin, "show", f"{branches[0]}:tools/test_tools.py").stdout

def test_push_to_another_branch_is_not_checked():
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY)
        git(work, "checkout", "-qb", "feature", env=env)
        (work / "tools" / "test_tools.py").write_text(FAILING_TESTS)
        git(work, "commit", "-qam", "red", env=env)
        assert git(work, "push", "origin", "feature", env=env).returncode == 0
        assert git(origin, "rev-parse", "feature").returncode == 0 and len(heads(origin)) == 1

def test_no_model_means_refusal_naming_the_tests():
    with tempfile.TemporaryDirectory() as tmp:
        work, origin, env = sandbox(tmp, FIX_REPLY, token=False)
        before = git(origin, "rev-parse", "main").stdout
        r = push_red_test(work, env)
        assert r.returncode == 1 and "FAIL test_triple" in r.stderr and "No fix was attempted" in r.stderr
        assert git(origin, "rev-parse", "main").stdout == before and not git(origin, "branch", "--list", "failed/*").stdout


def test_step_keeps_the_traceback_when_a_script_raises():
    """A KeyError in verify or render stops the step with a record that holds the traceback; a ValueError is a rejection."""
    keep = step.call_model, step.validate, step.build_input
    step.call_model = lambda cfg, text: {"reply": "{}", "turns": 1, "cost_usd": 0, "models": []}
    step.validate, step.build_input = (lambda op, text: json.loads(text)), (lambda op, extra="": "input")
    try:
        for where in ("verify", "render"):
            def boom(*a):
                raise KeyError("missing_field")
            op = {"dir": pathlib.Path("x"), "cfg": {}, "verify": boom if where == "verify" else (lambda o, c: {}), "render": boom if where == "render" else (lambda o, c, m: {})}
            try:
                step.run(op)
                raise AssertionError("a raising script did not stop the step")
            except step.StepError as e:
                assert "KeyError" in str(e) and "missing_field" in e.record["traceback"] and len(e.record["attempts"]) == 1
    finally:
        step.call_model, step.validate, step.build_input = keep


def test_report_failure_is_kept():
    """report.py raising on a hand-edited interpretation leaves failure.md with the step, the commit, the error, the file it refused and the traceback."""
    import trial
    with tempfile.TemporaryDirectory() as tmp:
        run = pathlib.Path(tmp) / "prime" / "runs" / "2026-12-18-1916"
        shutil.copytree(ROOT / "trials" / "prime" / "runs" / "2026-12-18-1916", run)
        (run / "interpretation.json").write_text(json.dumps({"headline": "h"}))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert trial.make_report(run) is False
        text = (run / "failure.md").read_text()
        assert "`report`" in text and "interpretation.json" in text and "Traceback" in text and '"headline"' in text


def test_solve_scorer_reads_the_envelope():
    task = {"id": "wrong", "number": {"label": "COUNT", "min": 0, "max": 10, "truth": 0.4}}
    assert verified("solve", {"value": 3, "reason": "r"}, task=task)[0] == {"value": 3}
    assert verified("solve", {"value": 11, "reason": "r"}, task=task)[0] == {"value": None}      # outside the range: no number


def test_replay_10_audit_md_regenerates_from_stored_json():
    records = sorted((ROOT / "ops" / "audit" / "runs").glob("*/record.jsonl"))
    records = [r for r in records if "output" in json.loads(r.read_text().splitlines()[0])]
    if not records:
        print("skipped: no stored audit record yet")
        return
    rec = json.loads(records[-1].read_text().splitlines()[0])
    again = step.rerender(step.load(ROOT / "ops" / "audit"), rec)["files"]["AUDIT.md"]
    assert again == (ROOT / "AUDIT.md").read_text(), "AUDIT.md differs from the one regenerated from the latest stored record"


def test_step_retries_once_when_verify_rejects():
    """A reply the check rejects is sent back once with the reason; a second rejection fails the step."""
    replies, seen = [], []
    def verify(out, ctx):
        if out["n"] != 2: raise ValueError(f"the figure {out['n']} is not in the results")
        return {}
    op = {"dir": pathlib.Path("x"), "cfg": {}, "instruction": "", "verify": verify, "render": lambda o, c, m: {"files": {}}}
    keep = step.call_model, step.validate, step.build_input
    step.call_model = lambda cfg, text: (seen.append(text), {"reply": replies.pop(0), "turns": 1, "cost_usd": 0, "models": []})[1]
    step.validate, step.build_input = (lambda op, text: json.loads(text)), (lambda op, extra="": "input")
    try:
        replies[:] = ['{"n": 1}', '{"n": 2}']
        rec = step.run(op)
        assert rec["output"] == {"n": 2} and rec["meta"]["attempts"] == 2 and "the figure 1 is not in the results" in seen[1]
        replies[:] = ['{"n": 1}', '{"n": 3}']
        try:
            step.run(op); raise AssertionError("a second rejection must fail the step")
        except step.StepError as e:
            assert "the figure 3" in str(e)
    finally:
        step.call_model, step.validate, step.build_input = keep

if __name__ == "__main__":
    failed = 0
    for name, fn in [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]:
        try:
            fn()
            print("ok  ", name)
        except Exception as e:
            failed += 1
            print("FAIL", name, "-", e)
    sys.exit(1 if failed else 0)
