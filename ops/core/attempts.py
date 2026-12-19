"""Pure: the one limit on every automatic repair or build loop (the hook's fix of a red push, the fix of a red main, eng's rounds on a design), and the line every halt says.
An attempt is one paid model call. After this many failed attempts the work stops, and its state is a branch that stands until someone clears it."""
ATTEMPTS = 3


def halt_line(what: str, attempts: int, branch: str) -> str:
    """What failed, how many attempts were made, and the branch that now holds them."""
    return f"{what} failed after {attempts} attempts; the branch {branch} holds them"
