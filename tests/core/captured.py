"""What the tests of core hand to code under test: receipts built from the captures of what `claude` really printed."""
import json
import pathlib
from datetime import datetime, timezone

from infra import claude

CAPTURES = pathlib.Path(__file__).resolve().parents[1] / "captures"


def receipt_of(exit_code: int, stdout: str, stderr: str, request: claude.Request | None = None) -> claude.Receipt:
    req = request or claude.Request(prompt="p", model="m")
    r = claude.read(exit_code, stdout, stderr)
    return claude.Receipt(id="r", started=datetime.now(timezone.utc), seconds=0.5, request=req, command=claude.command_of(req), exit_code=exit_code,
                          stdout=stdout, stderr=stderr, outcome=r.outcome, cost_usd=r.cost_usd, turns=r.turns, models=r.models)


def capture(name: str) -> claude.Receipt:
    return receipt_of(int((CAPTURES / f"{name}.exit").read_text()), (CAPTURES / f"{name}.stdout").read_text(), (CAPTURES / f"{name}.stderr").read_text())


def answered(reply: str, cost: float | None = 0.25) -> claude.Receipt:
    """The `answered` capture with another reply in it, and the cost the test names (None: the command printed none)."""
    printed = json.loads((CAPTURES / "answered.stdout").read_text())
    printed["result"] = reply
    if cost is None:
        del printed["total_cost_usd"]
    else:
        printed["total_cost_usd"] = cost
    return receipt_of(0, json.dumps(printed), "")


def timed_out() -> claude.Receipt:
    return claude.Receipt(id="t", started=datetime.now(timezone.utc), seconds=1.0, request=claude.Request(prompt="p", model="m"), command=("claude",),
                          exit_code=None, stdout="", stderr="", outcome=claude.TimedOut(seconds=1), cost_usd=None, turns=None, models=())
