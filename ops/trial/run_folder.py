"""Effects: read a run folder, compute what its report says, and write RESULTS.md and the charts beside the records."""
import pathlib

from pydantic import TypeAdapter, ValidationError

from ops.core.shapes import explain
from ops.trial.interpret.facts import prose_of, written_rows
from ops.trial.interpret.shapes import Stored
from ops.trial.report import RunFiles, charts, render
from ops.trial.results import Computed, compute
from ops.trial.settings import PredictionEntry, read_calls, read_predictions, read_trial


DRY_MARK = "DRY-RUN.txt"      # a dry run leaves this file in its folder; the report says so in its title


def read_interpretation(path: pathlib.Path) -> Stored | None:
    """interpretation.json if the run has one, in either format. A file that fits neither stops the run, naming the file and the field."""
    if not path.exists():
        return None
    try:
        return TypeAdapter(Stored).validate_json(path.read_text())
    except ValidationError as e:
        raise SystemExit(f"{path}: {explain(e)}")


def read_run_predictions(run: pathlib.Path) -> tuple[PredictionEntry, ...]:
    """The predictions the run was started with: its own copy of predictions.yaml, if the trial had one."""
    return read_predictions((run / "predictions.yaml").read_text(), str(run / "predictions.yaml")) if (run / "predictions.yaml").exists() else ()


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
    stored = read_interpretation(run / "interpretation.json")
    written = trial_dir / "PREDICTIONS.md"
    interp = None if stored is None else prose_of(stored, c, read_run_predictions(run), written_rows(written.read_text()) if written.exists() else ())
    failed = run / "interpretation-failed.txt"
    files = RunFiles((run / "trial.yaml").exists(), tuple(n for n in ("PLAN.md", "PREDICTIONS.md", "REPORT.md") if (trial_dir / n).exists()), failed.read_text() if failed.exists() else None, (run / DRY_MARK).exists())
    text = render(c, interp, files)
    for name, svg in charts(c, interp):
        (run / name).write_text(svg)
    (run / "RESULTS.md").write_text(text)
    print(f"Wrote {run}/RESULTS.md")
