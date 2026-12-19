"""Effects: read a run folder, compute what its report says, and write RESULTS.md and the charts beside the records."""
import pathlib

from pydantic import ValidationError

from ops.core.shapes import explain
from ops.trial.report import RunFiles, charts, render
from ops.trial.results import Computed, compute
from ops.trial.settings import Interpretation, read_calls, read_trial


def read_interpretation(path: pathlib.Path) -> Interpretation | None:
    """interpretation.json if the run has one. A file that lacks a field the report reads stops the run, naming the file and the field."""
    if not path.exists():
        return None
    try:
        return Interpretation.model_validate_json(path.read_text())
    except ValidationError as e:
        raise SystemExit(f"{path}: {explain(e)}")


def load_run(run: pathlib.Path) -> Computed:
    """Read a run folder's records and compute what the report says."""
    trial_dir = run.parent.parent
    cfg = run / "trial.yaml"
    where = cfg if cfg.exists() else trial_dir / "trial.yaml"
    t = read_trial(where.read_text(), str(where))
    original = read_trial((trial_dir / "trial.yaml").read_text(), str(trial_dir / "trial.yaml")) if (trial_dir / "trial.yaml").exists() else None
    return compute(t, read_calls((run / "calls.jsonl").read_text(), str(run / "calls.jsonl")), trial_dir.name, run.name, original)


def write_report(run: pathlib.Path) -> None:
    trial_dir = run.parent.parent
    c = load_run(run)
    interp = read_interpretation(run / "interpretation.json")
    failed = run / "interpretation-failed.txt"
    files = RunFiles((run / "trial.yaml").exists(), tuple(n for n in ("PLAN.md", "PREDICTIONS.md", "REPORT.md") if (trial_dir / n).exists()), failed.read_text() if failed.exists() else None)
    text = render(c, interp, files)
    for name, svg in charts(c, interp):
        (run / name).write_text(svg)
    (run / "RESULTS.md").write_text(text)
    print(f"Wrote {run}/RESULTS.md")
