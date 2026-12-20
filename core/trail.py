"""Pure: the properties named in the first column of TRAIL.md."""

__all__ = ["properties"]


def properties(trail_md: str) -> frozenset[str]:
    out: set[str] = set()
    for line in trail_md.splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 2 and cells[1] and cells[1] != "Property" and not set(cells[1]) <= set("-"):
            out.add(cells[1])
    return frozenset(out)
