"""The loop: build the input, call the model, read the reply as the step's output type, verify it (one retry with the reason if either rejects),
render, and hand back what to commit. It names no operation and no step; everything it needs is in the `Step` it is given.

A rejection is a value (`Rejected`) and gets one retry. An exception from a step's own code means that code is broken: the loop stops and the record keeps the traceback.
"""
import datetime
import json
import pathlib
import subprocess
import traceback
import zoneinfo
from typing import assert_never

from ops.core.model import CallFailed, Model, call_for
from ops.core.step import Accepted, Attempt, Chk, Ctx, Done, Failed, Meta, Out, Ren, Rejected, Step, StepRecord
from ops.core.tree import FileText

ROOT = pathlib.Path(__file__).absolute().parents[2]


def build_input(instruction: str, shown: str, files: tuple[FileText, ...], extra: str) -> str:
    parts = [instruction, shown, "## Your reply\n\nOne JSON value of the shape above, and nothing else: no code fence, no text before or after it."]
    parts += [f"## {f.path}\n\n{f.text.strip()}" for f in files]
    return "\n\n".join(parts + ([extra.strip()] if extra.strip() else []))


def retry_input(text: str, why: str) -> str:
    return text + f"\n\n## Your previous reply was rejected\n\n{why}\n\nReturn the corrected JSON value only."


def head(root: pathlib.Path) -> str:
    return subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def now_et() -> datetime.datetime:
    return datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York"))


def run(step: Step[Out, Ctx, Chk, Ren], ctx: Ctx, extra: str = "", model: Model | None = None, root: pathlib.Path = ROOT) -> Done[Ren] | Failed:
    """One pass of the loop. The files the step shows the model are read here; the model, git and the clock are used here and nowhere else."""
    call: Model = model or (lambda s, t, cwd: call_for(s, t, cwd))
    shown = tuple(FileText(path=f, text=(root / f).read_text()) for f in step.settings.files)
    text = build_input(step.instruction, step.output.shown(), shown, extra)
    rec = StepRecord(op=step.name, input=text, attempts=())
    prompt = text
    accepted: tuple[Out, Chk] | None = None
    try:
        for _ in range(2):
            got = call(step.settings, prompt, str(root))
            if isinstance(got, CallFailed):
                err = "model call failed: " + got.error
                return Failed(rec.model_copy(update={"error": err}), err)
            rec = rec.model_copy(update={"attempts": rec.attempts + (Attempt(reply=got.reply, turns=got.turns, cost_usd=got.cost_usd, models=got.models),)})
            value, why = step.output.read(got.reply)
            if value is not None:
                rec = rec.model_copy(update={"output": step.output.dump(value)})
                verdict = step.verify(value, ctx)
                match verdict:
                    case Accepted(checked):
                        accepted = (value, checked)
                        break
                    case Rejected(reason):
                        why = reason
                    case _ as never:
                        assert_never(never)
            last = rec.attempts[-1].model_copy(update={"error": why})
            rec = rec.model_copy(update={"attempts": rec.attempts[:-1] + (last,)})
            prompt = retry_input(text, why or "")
        if accepted is None:
            err = "rejected after one retry: " + (rec.attempts[-1].error or "")
            return Failed(rec.model_copy(update={"error": err}), err)
        out, checked = accepted
        a = rec.attempts
        meta = Meta(commit=head(root), model=step.settings.model, turns=sum(x.turns or 0 for x in a), cost=round(sum(x.cost_usd or 0 for x in a), 4),
                    attempts=len(a), when=now_et().strftime("%d %b %Y, %H:%M ET"))
        rec = rec.model_copy(update={"checked": checked.model_dump(mode="json"), "meta": meta})
        return Done(rec, step.render(out, checked, meta))
    except Exception as e:      # a script of the step raised: it is broken, not rejected
        err = f"{type(e).__name__}: {e}"
        return Failed(rec.model_copy(update={"error": err, "traceback": traceback.format_exc()}), err)


def rerender(step: Step[Out, Ctx, Chk, Ren], rec: StepRecord) -> Ren:
    """Render again from a stored record, with no model."""
    assert rec.meta is not None
    out, why = step.output.read(json.dumps(rec.output))
    assert out is not None, why
    return step.render(out, step.checked.model_validate_json(json.dumps(rec.checked)), rec.meta)
