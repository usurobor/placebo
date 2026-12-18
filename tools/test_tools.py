#!/usr/bin/env python3
"""Checks that run on every push: python3 tools/test_tools.py (exit 0 when all pass).

1. links:  every relative link in a .md file outside runs/ folders points to a file that exists.
2. report: tools/report.py regenerates a committed RESULTS.md (footer line aside).
3. scorer: the runner's own scoring functions give a perfect answer the top score and an empty answer the bottom.
"""
import pathlib, re, shutil, subprocess, sys, tempfile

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
    import run as runner
    task = {"answer": "42", "integer": 42}
    assert runner.right_mechanical(task, "reasoning\nANSWER: 42") is True
    assert runner.right_mechanical(task, "") is False
    assert runner.right_mechanical(task, "ANSWER: 41") is False
    assert runner.integer_outcome(task, "ANSWER: 42") == "correct"
    assert runner.integer_outcome(task, "ANSWER: 41") == "wrong"
    assert runner.integer_outcome(task, "") == "no-answer"
    import score
    key = {"d": [1, 2]}
    assert score.score(key, {"d": [1, 2]})["recall"] == 1.0
    assert score.score(key, {})["recall"] == 0.0


def test_trailers():
    """A `Trail:` line in a commit message must name a property that TRAIL.md lists."""
    import subprocess
    root = pathlib.Path(__file__).resolve().parent.parent
    words = set()
    for line in (root / "TRAIL.md").read_text().splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 2 and cells[1] and cells[1] != "Property" and not set(cells[1]) <= set("-"):
            words.add(cells[1])
    log = subprocess.run(["git", "-C", str(root), "log", "-30", "--format=%h%x09%(trailers:key=Trail,valueonly,separator=%x2C)"],
                         capture_output=True, text=True).stdout
    bad = []
    for line in log.splitlines():
        sha, _, values = line.partition("\t")
        for v in filter(None, (x.strip() for x in values.split(","))):
            if v not in words:
                bad.append(f"{sha}: Trail: {v}")
    assert not bad, "not a property in TRAIL.md: " + "; ".join(bad)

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
