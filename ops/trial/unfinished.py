"""Pure: which run folders hold unfinished work. A run folder with its calls and its settings and no RESULTS.md has not been reported; whether its interpretation was tried is visible in the folder."""
import re

from ops.core.tree import Tree

CALLS = re.compile(r"(trials/[^/]+/runs/[^/]+)/calls\.jsonl")


def unfinished(tree: Tree) -> tuple[str, ...]:
    """The run folders (as paths in the tree) that hold calls.jsonl and trial.yaml and no RESULTS.md. Other things under runs/ do not count."""
    paths = {f.path for f in tree.files}
    folders = sorted(m.group(1) for p in paths if (m := CALLS.fullmatch(p)))
    return tuple(f for f in folders if f"{f}/trial.yaml" in paths and f"{f}/RESULTS.md" not in paths)


def interpretation_tried(tree: Tree, folder: str) -> bool:
    """True when the folder holds an interpretation, the record of an attempt, or the reason one failed. A recorded failure is never tried again."""
    paths = {f.path for f in tree.files}
    return any(f"{folder}/{name}" in paths for name in ("interpretation.json", "interpret.jsonl", "interpretation-failed.txt"))
