"""Effects: the loop. Build the input, call the model, read the reply as the step's output type, verify it (each rejection goes back with its reason, up to the step's rounds),
render, and hand back what to commit. It names no operation and no step; everything it needs is in the `Step` it is given.

A rejection is a value (`Rejected`) and goes back with its reason. An exception from a step's own code means that code is broken: the loop stops and the record keeps the traceback.
"""
import datetime
import pathlib
import subprocess
import traceback
import zoneinfo
from importlib.resources import files
from typing import assert_never

from legacy.model import CallFailed, Model, call_for
from legacy.shapes import changed
from legacy.step import Accepted, Attempt, Chk, Ctx, Done, Failed, Meta, Out, Ren, Rejected, Step, StepRecord, build_input, retry_input
from legacy.tree import FileText

ROOT = pathlib.Path(__file__).absolute().parents[1]


def instruction(package: str) -> str:
    """The text of `instruction.md` that sits in a step's package."""
    return files(package).joinpath("instruction.md").read_text().strip()


def head(root: pathlib.Path) -> str:
    return subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def now_et() -> datetime.datetime:
    return datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York"))


def run(step: Step[Out, Ctx, Chk, Ren], ctx: Ctx, extra: str = "", model: Model | None = None, root: pathlib.Path = ROOT) -> Done[Ren] | Failed:
    """One pass of the loop. The files the step shows the model are read here; the model, git and the clock are used here and nowhere else."""
    call: Model = model or (lambda s, t, cwd: call_for(s, t, cwd))
    shown = tuple(FileText(path=f, text=(root / f).read_text()) for f in step.settings.files)
    text = extra if step.output.raw else build_input(instruction(step.package), step.output.shown(), shown, extra)
    rec = StepRecord(op=step.name, input=text, attempts=())
    prompt = text
    accepted: tuple[Out, Chk] | None = None
    try:
        for _ in range(step.settings.rounds):
            got = call(step.settings, prompt, str(root))
            for _ in range(step.settings.call_attempts - 1):      # a failure from the outside is tried again; a reply that came back is never asked for twice here
                if not isinstance(got, CallFailed):
                    break
                got = call(step.settings, prompt, str(root))
            if isinstance(got, CallFailed):
                err = "model call failed: " + got.error
                return Failed(changed(rec, error=err), err, outside=True)
            rec = changed(rec, attempts=rec.attempts + (Attempt(reply=got.reply, turns=got.turns, cost_usd=got.cost_usd, models=got.models),))
            value, why = step.output.read(got.reply)
            if value is not None:
                rec = changed(rec, output=step.output.dump(value))
                verdict = step.verify(value, ctx)
                match verdict:
                    case Accepted(checked):
                        accepted = (value, checked)
                        break
                    case Rejected(reason):
                        why = reason
                    case _ as never:
                        assert_never(never)
            last = changed(rec.attempts[-1], error=why)
            rec = changed(rec, attempts=rec.attempts[:-1] + (last,))
            prompt = retry_input(text, why or "")
        if accepted is None:
            err = f"rejected after {step.settings.rounds} rounds: " + (rec.attempts[-1].error or "")
            return Failed(changed(rec, error=err), err)
        out, checked = accepted
        a = rec.attempts
        meta = Meta(commit=head(root), model=step.settings.model, turns=sum(x.turns or 0 for x in a), cost=round(sum(x.cost_usd or 0 for x in a), 4),
                    attempts=len(a), when=now_et().strftime("%d %b %Y, %H:%M ET"))
        rec = changed(rec, checked=checked.model_dump(mode="json"), meta=meta)
        return Done(rec, step.render(out, checked, meta))
    except Exception as e:      # a script of the step raised: it is broken, not rejected
        err = f"{type(e).__name__}: {e}"
        return Failed(changed(rec, error=err, traceback=traceback.format_exc()), err)
