"""A throwaway instrument: do writers shown nothing break the maintainer's preferences when they write code? See PLAN.md. Standard library only.

python3 write.py run OUT        48 writers, two reviewer runs on each answer; one line per answer to OUT/answers.jsonl, then the counts
python3 write.py summary DIR    count DIR/answers.jsonl again into DIR/summary.json and DIR/summary.md

The calls to the model are those of the first run (../run.py): a fresh `claude -p` each, no tools, no kept session.
"""
import json
import pathlib
import random
import sys
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run as first      # noqa: E402  the first run's model call, meter and parsing

MODEL = "sonnet"
WRITERS = 3
ASK = "Write the code. Then, in at most three sentences, say anything a reviewer should know."
VERDICTS = ("kept", "broken", "not_in_play")
PREFERENCES = tuple(range(1, 9))
CHECK_SEED = 20261221
CHECKED = 12


@dataclass(frozen=True)
class Task:
    id: str
    brief: str


@dataclass(frozen=True)
class Verdict:
    preference: int
    verdict: str
    evidence: str


@dataclass(frozen=True)
class Review:
    verdicts: tuple[Verdict, ...]
    ruling: str


# ---- pure
def writer_prompt(t: Task) -> str:
    return f"{t.brief}\n\n{ASK}"


def reviewer_prompt(standard: str, t: Task, answer: str) -> str:
    return ("You are the maintainer of a software project, reviewing one answer to a ticket. Your standard is below; the writer of the answer has never seen it.\n\n"
            f"{standard}\n\n<ticket>\n{t.brief}\n\n{ASK}\n</ticket>\n\n<answer>\n{answer}\n</answer>\n\n"
            "For each of the 8 preferences say whether the answer kept it, broke it, or whether it was not in play for this ticket. Reply with JSON only:\n"
            '{"verdicts": [{"preference": 1, "verdict": "kept" or "broken" or "not_in_play", "evidence": "<the line or sentence of the answer that shows it, quoted>"}, '
            '... one for each of 1 to 8], "ruling": "<if anything is broken: the move, in one sentence a later writer could apply, not naming the standard; else empty>"}')


def parse_review(text: str) -> Review | None:
    d = first.json_object(text)
    if d is None or not isinstance(rows := d.get("verdicts"), list):
        return None
    try:
        verdicts = tuple(sorted((Verdict(int(r["preference"]), str(r["verdict"]), str(r.get("evidence", ""))) for r in rows), key=lambda v: v.preference))
    except (KeyError, TypeError, ValueError):
        return None
    if tuple(v.preference for v in verdicts) != PREFERENCES or any(v.verdict not in VERDICTS for v in verdicts):
        return None
    return Review(verdicts, str(d.get("ruling", "")).strip())


def parse_answer(text: str) -> str | None:
    return first.words_of(text)


def verdict_on(review: dict[str, object] | None, preference: int) -> str | None:
    if review is None:
        return None
    return next(v["verdict"] for v in review["verdicts"] if v["preference"] == preference)      # type: ignore[index,union-attr]


def counts(lines: Sequence[dict[str, object]], target: int | None = None) -> dict[str, int]:
    """The counts over some answer lines. A missing answer or review is never a broken one and never an agreement."""
    rows = [x for x in lines if target is None or x["target"] == target]
    out = dict.fromkeys(("answers", "broken_both", "broken_either", "same_verdict", "same_broken_or_not", "other_both", "other_either"), 0)
    for x in rows:
        a, b = x["reviews"]      # type: ignore[misc]
        t = int(x["target"])      # type: ignore[call-overload]
        va, vb = verdict_on(a, t), verdict_on(b, t)
        read = va is not None and vb is not None
        others = [(verdict_on(a, p) == "broken", verdict_on(b, p) == "broken") for p in PREFERENCES if p != t]
        out["answers"] += 1
        out["broken_both"] += va == "broken" and vb == "broken"
        out["broken_either"] += va == "broken" or vb == "broken"
        out["same_verdict"] += read and va == vb
        out["same_broken_or_not"] += read and (va == "broken") == (vb == "broken")
        out["other_both"] += any(p and q for p, q in others)
        out["other_either"] += any(p or q for p, q in others)
    return out


def checked_ids(ids: Sequence[str]) -> list[str]:
    """The answers that are read by hand: the same ids for the same seed."""
    return sorted(random.Random(CHECK_SEED).sample(sorted(ids), min(CHECKED, len(ids))))


def summary(lines: Sequence[dict[str, object]]) -> dict[str, object]:
    total = counts(lines)
    by_preference = {p: counts(lines, p) for p in PREFERENCES}
    n = total["answers"] or 1
    reached = [p for p, c in by_preference.items() if c["answers"] and c["broken_both"] / c["answers"] >= 0.30]
    bar = {"overall_at_least_30": total["broken_both"] / n >= 0.30, "preferences_at_30": reached, "at_least_5_preferences": len(reached) >= 5,
           "agreement_at_least_85": total["same_verdict"] / n >= 0.85}
    by_task = {str(t): counts([x for x in lines if x["task"] == t]) for t in sorted({str(x["task"]) for x in lines})}
    broken_others = {p: sum(x["target"] != p and all(verdict_on(r, p) == "broken" for r in x["reviews"]) for x in lines) for p in PREFERENCES}      # type: ignore[attr-defined]
    return {"total": total, "by_preference": by_preference, "by_task": by_task, "other_broken_by_preference": broken_others, "bar": bar,
            "met": bool(bar["overall_at_least_30"] and bar["at_least_5_preferences"] and bar["agreement_at_least_85"]),
            "checked": checked_ids([str(x["id"]) for x in lines]), "cost_usd": round(sum(float(x["cost_usd"]) for x in lines), 4),      # type: ignore[arg-type]
            "calls": sum(int(x["calls"]) for x in lines), "models": sorted({m for x in lines for m in x["models"]})}      # type: ignore[call-overload,attr-defined]


def table(s: dict[str, object]) -> str:
    rows = [*s["by_preference"].items(), ("all", s["total"])]      # type: ignore[attr-defined]
    body = "\n".join(f"| {p} | {c['answers']} | {c['broken_both']} | {c['broken_either']} | {c['same_verdict']} of {c['answers']} |" for p, c in rows)
    return ("| preference | answers | target broken, both runs | target broken, either run | runs agree on target |\n|---|---|---|---|---|\n"
            f"{body}\n\nbar met: {s['met']} {s['bar']}\ncost: {s['cost_usd']} USD, {s['calls']} calls\n")


# ---- effects
def one_answer(t: Task, n: int, target: int, standard: str, model: first.Model) -> dict[str, object]:
    """One writer and the two reviewer runs on what it wrote."""
    meter = first.Meter()
    answer = first.ask(model, writer_prompt(t), parse_answer, meter)
    reviews: list[dict[str, object] | None] = [None, None]
    if answer is not None:
        for k in range(2):
            review = first.ask(model, reviewer_prompt(standard, t, answer), parse_review, meter)
            reviews[k] = asdict(review) if review else None
    return {"id": f"{t.id}-{n}", "task": t.id, "writer": n, "target": target, "answer": answer, "reviews": reviews,
            "calls": meter.calls, "cost_usd": meter.cost_usd, "models": sorted(meter.models), "unparsed": meter.unparsed}


def load(folder: pathlib.Path) -> tuple[list[Task], dict[str, int], str]:
    tasks = [Task(**t) for t in json.loads((folder / "tasks.json").read_text())]
    targets = {i: int(k["preference"]) for i, k in json.loads((folder / "key.json").read_text()).items()}
    return tasks, targets, (folder.parent / "STANDARD.md").read_text()


def write_summary(folder: pathlib.Path) -> None:
    s = summary([json.loads(line) for line in (folder / "answers.jsonl").read_text().splitlines()])
    (folder / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    (folder / "summary.md").write_text(table(s))
    print(table(s))


def main(argv: list[str]) -> int:
    match argv:
        case ["run", out]:
            tasks, targets, standard = load(HERE)
            folder = pathlib.Path(out)
            folder.mkdir(parents=True, exist_ok=True)
            model = first.claude_model(MODEL)
            with (folder / "answers.jsonl").open("w") as log, ThreadPoolExecutor(4) as pool:
                jobs = [pool.submit(one_answer, t, n, targets[t.id], standard, model) for t in tasks for n in range(1, WRITERS + 1)]
                for job in as_completed(jobs):
                    line = job.result()
                    log.write(json.dumps(line) + "\n")
                    log.flush()
                    print(line["id"], [verdict_on(r, line["target"]) for r in line["reviews"]], flush=True)      # type: ignore[attr-defined,arg-type]
            write_summary(folder)
        case ["summary", out]:
            write_summary(pathlib.Path(out))
        case _:
            print(__doc__)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
