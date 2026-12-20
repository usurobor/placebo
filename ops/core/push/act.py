"""Effects: carry out what the push decided: let it through or refuse it, printing the reasons."""
import sys
from typing import assert_never

from ops.core.push.shapes import Action, Allow, Refuse


def carry_out(action: Action) -> int:
    match action:
        case Allow():
            return 0
        case Refuse(reasons=reasons):
            print("push refused: " + "\n".join(reasons), file=sys.stderr)
            return 1
        case _:
            assert_never(action)
