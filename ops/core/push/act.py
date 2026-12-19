"""Effects: carry out what the push decided: let it through, refuse it, or ask the eng operation for a fix and commit its answer."""
import datetime
import pathlib
import subprocess
import sys
import tempfile
import zoneinfo
from typing import assert_never

from ops.core.push.gather import clean_env, git
from ops.core.step import StepRecord
from ops.core.push.pure import fix_message
from ops.core.push.shapes import Action, Allow, Fix, Refuse


def fix(action: Fix) -> int:
    red = action.red
    name = red.fails[0].split()[1]
    added = [p for p in git("show", "--name-only", "--diff-filter=A", "--format=", "HEAD").stdout.split() if p.startswith("ops/eng/code/runs/") and p.endswith("record.jsonl")]
    why = StepRecord.model_validate_json(git("show", f"HEAD:{added[0]}").stdout).error if added else None
    with tempfile.TemporaryDirectory() as tmp:
        request, message = pathlib.Path(tmp, "request.md"), pathlib.Path(tmp, "message")
        request.write_text("## Request\n\nThe tests fail on the commit about to be pushed to main. Fix the code so they pass.\n\n## Failing tests\n\n"
                           + "\n".join(l for l in red.output.splitlines() if not l.startswith("ok"))[-6000:] + "\n"
                           + (f"\n## The previous attempt was rejected\n\n{why}\n" if why else ""))
        runs = f"ops/eng/code/runs/{datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')):%Y-%m-%d-%H%M%S}-{red.fixes_left}"
        p = subprocess.run([sys.executable, "-m", "ops.eng", "--fix", "--extra", str(request), "--runs", runs, "--message", str(message)], env=clean_env(), capture_output=True, text=True)
        text = fix_message(red.fails, message.read_text() if p.returncode == 0 else None, p.stderr)
    git("add", "-A", "tools", "ops")
    subprocess.run(["git", "commit", "-q", "-F", "-"], input=text, text=True)
    print(f"push refused: the tests fail ({name}); {'a fix' if p.returncode == 0 else 'the record of a failed attempt'} is committed. Push again: python3 tools/push.py", file=sys.stderr)
    return 1


def carry_out(action: Action) -> int:
    match action:
        case Allow():
            return 0
        case Refuse(reasons=reasons):
            print("push refused: " + "\n".join(reasons), file=sys.stderr)
            return 1
        case Fix():
            return fix(action)
        case _:
            assert_never(action)
