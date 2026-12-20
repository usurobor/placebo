"""Pure: what eng decides: the next action from a branch's state, whether the code meets the design, which behaviours lack a test, and what each step is shown."""
import re

from ops.eng import attempts
from legacy.edits import test_defs
from legacy.tree import FileText, Tree
from ops.eng.shapes import Action, BranchState, Design, DoCode, DoDesign, DoRedesign, DoTest, GiveUp, Land

def next_action(s: BranchState) -> Action:
    """A function of the branch alone: where the work stands says what is next."""
    d = s.design
    if s.halted:
        return GiveUp(step="eng", reason="halted: add a commit of type request to this branch to take it up again")
    if d is None and s.request is not None:
        return DoDesign() if s.spent.design < 1 else GiveUp(step="design", reason="no design was accepted")
    if d is not None and s.untested and not d.unchanged:
        return DoTest() if s.spent.test < 1 else GiveUp(step="test", reason=f"no failing test names: {', '.join(s.untested)}")
    if s.red or s.unmet:
        if s.spent.code < attempts.ATTEMPTS:
            return DoCode()
        return DoRedesign() if d is not None and s.redesigns < 1 else GiveUp(step="code", reason=s.rejected or s.unmet or "the tests still fail")      # the middle is asked again, once
    return Land() if s.ahead else GiveUp(step="eng", reason="no request commit and no failing test on this branch")


def failures(output: str) -> str:
    """The FAIL lines of a test run with the lines that follow each, not the passing tests or what other tests printed: what a model needs to repair."""
    out: list[str] = []
    keep = False
    for line in output.splitlines():
        keep = line.startswith("FAIL") or (keep and not line.startswith("ok"))
        if keep:
            out.append(line)
    return "\n".join(out)[-3000:]


def untested(d: Design, tests_source: str) -> tuple[str, ...]:
    names = [t.name for t in test_defs(tests_source)]
    return tuple(b.id for b in d.behaviours if not any(b.id in n for n in names))


def within(touches: tuple[str, ...], path: str) -> bool:
    return any(path == t or path.startswith(t.rstrip("/") + "/") for t in touches)


def counted(path: str) -> bool:
    """The tracked code the budget counts: tools/, kernel/, legacy/, core/ and ops/ without runs, JSON, the tests and their fixtures."""
    parts = path.split("/")
    return parts[0] in ("tools", "kernel", "legacy", "core", "ops") and not {"runs", "fixtures"} & set(parts) and path != "tools/test_tools.py" and not path.endswith(".json")


def code_of(tree: Tree) -> frozenset[FileText]:
    return frozenset(f for f in tree.files if f.text and counted(f.path))      # an emptied file is a deleted file


def gone(entry: str, code: frozenset[FileText]) -> bool:
    """A path is gone when no file is at it or under it; a name, when no word of the code is it."""
    if "/" in entry:
        return not any(f.path == entry or f.path.startswith(entry + "/") for f in code)
    return not any(re.search(rf"\b{re.escape(entry)}\b", f.text) for f in code)


def unmet(d: Design, before: Tree, after: Tree) -> str | None:
    """Why `after` does not meet the design's budget, or None. Lines are counted as `wc -l` does."""
    old, new = code_of(before), code_of(after)
    net = sum(f.text.count("\n") for f in new) - sum(f.text.count("\n") for f in old)
    if old == new:
        return "the code is the same as before: nothing was done"
    if net > d.net_lines:
        return f"the code changed by {net:+d} lines; the design allows at most {d.net_lines:+d}"
    left = [x for x in d.delete if not gone(x, new)]
    return f"the design deletes these, and they are still there: {left}" if left else None


def listing(tree: Tree) -> str:
    return "\n".join(f"{f.path} {f.text.count(chr(10))}" for f in tree.files if "runs" not in f.path.split("/"))


def request_text(intent: str, design: Design | None, problem: str, tree: Tree | None = None) -> str:
    """What a step is shown beside its instruction: the request, the design, what fails now (the failing tests, or the budget missed), and for the design step the repository's files."""
    parts = [("The request", intent), ("The design", design.model_dump_json(indent=1) if design else ""), ("What fails now", problem[-6000:]),
             ("The repository's files, with line counts", listing(tree) if tree else "")]
    return "\n\n".join(f"## {title}\n\n{text.strip()}" for title, text in parts if text.strip())
