"""The properties named in the first column of TRAIL.md."""
import pathlib

def words(root):
    out = set()
    for line in (pathlib.Path(root) / "TRAIL.md").read_text().splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 2 and cells[1] and cells[1] != "Property" and not set(cells[1]) <= set("-"):
            out.add(cells[1])
    return out
