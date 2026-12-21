"""A throwaway instrument: do rejections fall when a reviewer's rulings are kept and shown to later writers? See PLAN.md. Standard library only.

python3 learn.py check OUT [ID...]   headroom: two blank writers on each task, two reviews each; which tasks have a broken target
python3 learn.py games OUT           the eight games: NONE, RAW and GENERAL on both orders, then PLACEBO (it needs RAW's counts)
python3 learn.py go OUT              what the file RUN asks for: "check <round> [ID...]" or "games"
python3 learn.py summary DIR         count the logs in DIR again into DIR/summary.json and DIR/summary.md

The calls to the model are those of the first run (../run.py): a fresh `claude -p` each, in its own process and its own empty directory, no tools, no kept session.
"""
import json
import pathlib
import random
import sys
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, replace

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run as first      # noqa: E402  the first run's model call, meter, record and arm texts

MODEL = "sonnet"
ASK = "Write the code. Then, in at most three sentences, say anything a reviewer should know."
VERDICTS = ("kept", "broken", "not_in_play")
PREFERENCES = (1, 2, 3)
ARMS = ("NONE", "RAW", "GENERAL", "PLACEBO")
SEEDS = (1, 2)
CHECK_WRITERS = 2
CHECK_SEED = 20261222
CHECKED = 12
BUCKETS = ((1, 2), (3, 5), (6, 8))
Write = Callable[[dict[str, object]], None]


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
    gist: str


@dataclass(frozen=True)
class Inputs:
    tasks: tuple[Task, ...]
    targets: dict[str, int]
    standard: str


@dataclass(frozen=True)
class State:
    records: tuple[first.Record, ...] = ()
    rules: str = ""


# ---- pure: prompts and parsing
def writer_prompt(shown: str, t: Task) -> str:
    before = f"{shown}\n\n" if shown else ""
    return f"{before}{t.brief}\n\n{ASK}"


def reviewer_prompt(standard: str, t: Task, answer: str) -> str:
    return ("You are the maintainer of a software project, reviewing one answer to a ticket. Your standard is below; the writer of the answer has never seen it.\n\n"
            f"{standard}\n\n<ticket>\n{t.brief}\n\n{ASK}\n</ticket>\n\n<answer>\n{answer}\n</answer>\n\n"
            "For each of the 3 preferences say whether the answer kept it, broke it, or whether it was not in play for this ticket. Reply with JSON only:\n"
            '{"verdicts": [{"preference": 1, "verdict": "kept" or "broken" or "not_in_play", "evidence": "<the line or sentence of the answer that shows it, quoted>"}, '
            '... one for each of 1 to 3], "ruling": "<if anything is broken: the move, as one sentence a later writer on a DIFFERENT project could apply, '
            'not naming or quoting the standard; else empty>", "gist": "<the task in one sentence>"}')


def parse_review(text: str) -> Review | None:
    d = first.json_object(text)
    if d is None or not isinstance(rows := d.get("verdicts"), list):
        return None
    try:
        verdicts = tuple(sorted((Verdict(int(r["preference"]), str(r["verdict"]), str(r.get("evidence", ""))) for r in rows), key=lambda v: v.preference))
    except (KeyError, TypeError, ValueError):
        return None
    ruling, gist = str(d.get("ruling") or "").strip(), first.words_of(d.get("gist"))
    if tuple(v.preference for v in verdicts) != PREFERENCES or any(v.verdict not in VERDICTS for v in verdicts) or not gist:
        return None
    if not ruling and any(v.verdict == "broken" for v in verdicts):
        return None
    return Review(verdicts, ruling, gist)


# ---- pure: judging
def broken(review: Review, preference: int) -> bool:
    return any(v.preference == preference and v.verdict == "broken" for v in review.verdicts)


def rejected(reviews: Sequence[Review], target: int) -> bool:
    """Both calls say the target is broken."""
    return all(broken(r, target) for r in reviews)


def shown_text(arm: str, state: State, placebo: Sequence[first.Record], count: int) -> str:
    """What a writer of an arm is shown; `count` is how many records the RAW game of the same order had kept by now."""
    if arm == "PLACEBO":
        return first.shown_text("RAW", placebo[:count], "")
    return first.shown_text(arm, state.records, state.rules)


def bucket_of(occurrence: int) -> str:
    return next(f"{a}-{b}" for a, b in BUCKETS if a <= occurrence <= b)


def cell(lines: Sequence[dict[str, object]]) -> dict[str, int]:
    """The counts over some game lines. A broken call is never a rejection; it is counted apart."""
    return {"tasks": len(lines), "rejected": sum(bool(x.get("rejected")) for x in lines), "either": sum(bool(x.get("either")) for x in lines),
            "broken_calls": sum(bool(x.get("broken_call")) for x in lines),
            "other": sum(bool(x.get("other_broken")) for x in lines)}


def checked_ids(ids: Sequence[str]) -> list[str]:
    return sorted(random.Random(CHECK_SEED).sample(sorted(ids), min(CHECKED, len(ids))))


def summary(logs: dict[str, list[dict[str, object]]]) -> dict[str, object]:
    """Logs by game name (`ARM-SEED`), each a list of step lines and one end line."""
    steps = [x for lines in logs.values() for x in lines if not x.get("end")]
    ends = {name: lines[-1] for name, lines in logs.items() if lines and lines[-1].get("end")}
    arms = [a for a in ARMS if any(x["arm"] == a for x in steps)]
    of = {a: [x for x in steps if x["arm"] == a] for a in arms}
    return {
        "by_third": {a: {str(t): cell([x for x in of[a] if x["third"] == t]) for t in (1, 2, 3)} | {"all": cell(of[a])} for a in arms},
        "by_occurrence": {a: {f"{lo}-{hi}": cell([x for x in of[a] if bucket_of(int(x["occurrence"])) == f"{lo}-{hi}"]) for lo, hi in BUCKETS} for a in arms},      # type: ignore[call-overload]
        "by_preference": {a: {str(p): cell([x for x in of[a] if x["preference"] == p]) for p in PREFERENCES} for a in arms},
        "shown_words_by_third": {a: {str(t): round(sum(int(x["shown_words"]) for x in of[a] if x["third"] == t) / max(1, sum(x["third"] == t for x in of[a])))      # type: ignore[call-overload]
                                     for t in (1, 2, 3)} for a in arms},
        "end": {name: {"shown_words": len(str(e["shown_at_end"]).split()), "records": len(e["records"]), "rules": e["rules"]} for name, e in sorted(ends.items())},      # type: ignore[arg-type]
        "complete": sorted(ends),
        "checked": checked_ids([f"{x['arm']}-{x['seed']}-{x['id']}" for x in steps]),
        "calls": sum(int(e["calls"]) for e in ends.values()), "cost_usd": round(sum(float(e["cost_usd"]) for e in ends.values()), 4),      # type: ignore[call-overload,arg-type]
        "unparsed": sum(int(e["unparsed"]) for e in ends.values()), "models": sorted({m for e in ends.values() for m in e["models"]}),      # type: ignore[call-overload,attr-defined]
    }


def table(s: dict[str, object]) -> str:
    def rows(part: str, cols: Sequence[str]) -> str:
        head = "| arm | " + " | ".join(cols) + " |\n|" + "---|" * (len(cols) + 1) + "\n"
        return head + "".join(f"| {a} | " + " | ".join(f"{c[k]['rejected']}/{c[k]['tasks']} (either {c[k]['either']})" for k in cols) + " |\n"
                              for a, c in s[part].items())      # type: ignore[attr-defined]
    return (rows("by_third", ("1", "2", "3", "all")) + "\n" + rows("by_occurrence", tuple(f"{a}-{b}" for a, b in BUCKETS)) + "\n" +
            "".join(f"{n}: {e['records']} records, {e['shown_words']} words shown at end\n" for n, e in s["end"].items()) +      # type: ignore[attr-defined]
            f"calls {s['calls']}, cost {s['cost_usd']} USD, unparsed {s['unparsed']}, complete {s['complete']}\n")


# ---- effects
def review_twice(standard: str, t: Task, answer: str, model: first.Model, meter: first.Meter) -> list[Review | None]:
    meters = [first.Meter(), first.Meter()]
    with ThreadPoolExecutor(2) as pool:
        reviews = list(pool.map(lambda m: first.ask(model, reviewer_prompt(standard, t, answer), parse_review, m), meters))
    for m in meters:
        add(meter, m)
    return reviews


def add(total: first.Meter, m: first.Meter) -> None:
    total.calls += m.calls
    total.cost_usd += m.cost_usd
    total.models |= m.models
    total.unparsed += m.unparsed


def attempt(shown: str, t: Task, standard: str, model: first.Model, meter: first.Meter) -> tuple[str | None, list[Review | None]]:
    """One fresh writer and, on what it wrote, two fresh reviewers."""
    answer = first.ask(model, writer_prompt(shown, t), first.words_of, meter)
    return answer, review_twice(standard, t, answer, model, meter) if answer else [None, None]


def judged(reviews: list[Review | None], target: int) -> dict[str, object]:
    read = [r for r in reviews if r is not None]
    if len(read) < 2:
        return {"broken_call": True, "rejected": False, "either": False, "other_broken": False}
    return {"broken_call": False, "rejected": rejected(read, target), "either": any(broken(r, target) for r in read),
            "other_broken": any(all(broken(r, p) for r in read) for p in PREFERENCES if p != target)}


def keep(arm: str, state: State, reviews: list[Review | None], outcome: dict[str, object], model: first.Model, meter: first.Meter) -> State:
    """After a rejection: the first call's gist and ruling are kept; GENERAL rewrites all it has kept."""
    if not outcome["rejected"] or reviews[0] is None:
        return state
    records = (*state.records, first.Record(reviews[0].gist, reviews[0].ruling))
    rules = state.rules
    if arm == "GENERAL":
        rules = first.ask(model, first.general_prompt(records), first.parse_rules, meter) or rules
    return State(records, rules)


def play(arm: str, seed: int, inputs: Inputs, placebo: Sequence[first.Record], counts: Sequence[int], model: first.Model, write: Write) -> None:
    """One game: the tasks in the order of the seed; a line per task, then one line that ends the game."""
    by_id = {t.id: t for t in inputs.tasks}
    state, total, met = State(), first.Meter(), dict.fromkeys(PREFERENCES, 0)
    order = first.order([t.id for t in inputs.tasks], seed)
    for index, task_id in enumerate(order):
        target, meter = inputs.targets[task_id], first.Meter()
        met[target] += 1
        shown = shown_text(arm, state, placebo, counts[index] if counts else 0)
        answer, reviews = attempt(shown, by_id[task_id], inputs.standard, model, meter)
        outcome = judged(reviews, target)
        before, state = len(state.records), keep(arm, state, reviews, outcome, model, meter)
        add(total, meter)
        write({"arm": arm, "seed": seed, "index": index, "third": first.third_of(index, len(order)), "id": task_id, "preference": target,
               "occurrence": met[target], "records_before": before, "records_shown": counts[index] if arm == "PLACEBO" else before if arm == "RAW" else None,
               "shown": shown, "shown_words": len(shown.split()), "answer": answer, "reviews": [asdict(r) if r else None for r in reviews]} |
              outcome | {"kept": asdict(state.records[-1]) if len(state.records) > before else None, "rules_after": state.rules,
                         "calls": meter.calls, "cost_usd": meter.cost_usd})
    write({"arm": arm, "seed": seed, "end": True, "shown_at_end": shown_text(arm, state, placebo, counts[-1] if counts else 0), "rules": state.rules,
           "records": [asdict(r) for r in state.records], "calls": total.calls, "cost_usd": total.cost_usd, "models": sorted(total.models), "unparsed": total.unparsed})


def play_to_file(arm: str, seed: int, inputs: Inputs, placebo: Sequence[first.Record], counts: Sequence[int], model: first.Model, out: pathlib.Path) -> None:
    with (out / f"{arm}-{seed}.jsonl").open("w") as log:
        def write(line: dict[str, object]) -> None:
            log.write(json.dumps(line) + "\n")
            log.flush()
            print(arm, seed, line.get("index", "end"), line.get("id", ""), "rejected" if line.get("rejected") else "", flush=True)
        play(arm, seed, inputs, placebo, counts, model, write)


def read_logs(folder: pathlib.Path) -> dict[str, list[dict[str, object]]]:
    return {p.stem: [json.loads(line) for line in p.read_text().splitlines()] for p in sorted(folder.glob("*-[0-9].jsonl"))}


def games(inputs: Inputs, placebo: Sequence[first.Record], model: first.Model, out: pathlib.Path) -> None:
    with ThreadPoolExecutor(6) as pool:
        for job in [pool.submit(play_to_file, arm, seed, inputs, (), (), model, out) for arm in ("NONE", "RAW", "GENERAL") for seed in SEEDS]:
            job.result()
    raw = read_logs(out)
    with ThreadPoolExecutor(2) as pool:
        for job in [pool.submit(play_to_file, "PLACEBO", seed, inputs, placebo,
                                [int(x["records_before"]) for x in raw[f"RAW-{seed}"] if not x.get("end")], model, out) for seed in SEEDS]:      # type: ignore[call-overload]
            job.result()
    write_summary(out)


def write_summary(folder: pathlib.Path) -> None:
    s = summary(read_logs(folder))
    (folder / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
    (folder / "summary.md").write_text(table(s))
    print(table(s))


def check_one(t: Task, n: int, inputs: Inputs, model: first.Model) -> dict[str, object]:
    meter = first.Meter()
    answer, reviews = attempt("", t, inputs.standard, model, meter)
    return {"id": f"{t.id}-{n}", "task": t.id, "preference": inputs.targets[t.id], "answer": answer, "reviews": [asdict(r) if r else None for r in reviews]} | \
        judged(reviews, inputs.targets[t.id]) | {"calls": meter.calls, "cost_usd": meter.cost_usd, "models": sorted(meter.models), "unparsed": meter.unparsed}


def check(inputs: Inputs, ids: Sequence[str], model: first.Model, out: pathlib.Path) -> None:
    tasks = [t for t in inputs.tasks if not ids or t.id in ids]
    with ThreadPoolExecutor(4) as pool:
        lines = list(pool.map(lambda tn: check_one(tn[0], tn[1], inputs, model), [(t, n) for t in tasks for n in range(1, CHECK_WRITERS + 1)]))
    (out / "answers.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))
    kept = sorted(t.id for t in tasks if any(x["rejected"] for x in lines if x["task"] == t.id))
    result = {"checked": len(tasks), "qualified": kept, "failed": sorted({t.id for t in tasks} - set(kept)),
              "answers": {x["id"]: [x["rejected"], x["either"]] for x in lines}, "broken_calls": sum(bool(x["broken_call"]) for x in lines),
              "calls": sum(int(x["calls"]) for x in lines), "cost_usd": round(sum(float(x["cost_usd"]) for x in lines), 4)}      # type: ignore[call-overload,arg-type]
    (out / "summary.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


def load(folder: pathlib.Path) -> Inputs:
    tasks = tuple(Task(**t) for t in json.loads((folder / "tasks.json").read_text()))
    targets = {i: int(k["preference"]) for i, k in json.loads((folder / "key.json").read_text()).items()}
    return Inputs(tasks, targets, (folder / "STANDARD-3.md").read_text())


def load_placebo(folder: pathlib.Path) -> tuple[first.Record, ...]:
    return tuple(first.Record(**r) for r in json.loads((folder / "placebo.json").read_text()))


def main(argv: list[str]) -> int:
    match argv:
        case ["check", out, *ids]:
            pathlib.Path(out).mkdir(parents=True, exist_ok=True)
            check(load(HERE), ids, first.claude_model(MODEL), pathlib.Path(out))
        case ["games", out]:
            pathlib.Path(out).mkdir(parents=True, exist_ok=True)
            games(load(HERE), load_placebo(HERE), first.claude_model(MODEL), pathlib.Path(out))
        case ["go", out]:
            what = (HERE / "RUN").read_text().split()
            if what[:1] == ["check"]:
                return main(["check", out, *what[2:]])
            return main([*what, out])
        case ["summary", out]:
            write_summary(pathlib.Path(out))
        case _:
            print(__doc__)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
