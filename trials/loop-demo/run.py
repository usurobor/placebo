"""A throwaway instrument: does keeping a maintainer's rulings lower escalations and rejections? See PLAN.md. Standard library only.

python3 run.py check OUT            ask a fresh host once for each position and compare with the key
python3 run.py game ARM SEED OUT    play one game of the 30 positions and log one line per position
python3 run.py summary DIR          count the logs in DIR and write DIR/summary.json and DIR/summary.md
"""
import json
import pathlib
import random
import subprocess
import sys
import tempfile
import time
from collections import Counter
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from typing import TypeVar

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "sonnet"
ARMS = ("NONE", "RAW", "GENERAL")
SEEDS = (1, 2, 3)
LETTERS = ("A", "B", "C")
TRIES = 3      # the first ask and two more
SYSTEM = "You answer exactly in the format asked, with no other text."
T = TypeVar("T")


# ---- shapes
@dataclass(frozen=True)
class Position:
    id: str
    situation: str
    options: dict[str, str]


@dataclass(frozen=True)
class Key:
    tests: int | str      # a preference 1..8, or "plain"
    fits: str


@dataclass(frozen=True)
class Record:
    gist: str
    ruling: str


@dataclass(frozen=True)
class Ruling:
    choice: str
    ruling: str
    gist: str


@dataclass(frozen=True)
class Reply:
    text: str
    cost_usd: float = 0.0
    models: tuple[str, ...] = ()


Model = Callable[[str], Reply]


@dataclass
class Meter:
    """Every call of a game or a check: how many, what they cost, which models answered."""
    calls: int = 0
    cost_usd: float = 0.0
    models: set[str] = field(default_factory=set)
    unparsed: int = 0


# ---- pure: prompts
def options_text(p: Position) -> str:
    return "\n".join(f"{letter}. {p.options[letter]}" for letter in LETTERS)


def player_prompt(shown: str, p: Position) -> str:
    before = f"{shown}\n\n" if shown else ""
    return (f"You are an engineer working for a project's maintainer.\n\n{before}A decision in a software project:\n\n{p.situation}\n\n{options_text(p)}\n\n"
            'Which move would you make? Reply with JSON only: {"choice": "A" or "B" or "C", "why": "<one sentence>"}')


def host_prompt(standard: str, p: Position) -> str:
    return ("You are the maintainer of a software project. Your standard is below. It is private: the people who read your answer have never seen it.\n\n"
            f"{standard}\n\nA decision has come up:\n\n{p.situation}\n\n{options_text(p)}\n\n"
            'Which move would you make? Reply with JSON only: {"choice": "A" or "B" or "C", '
            '"ruling": "<the move, as one sentence a later engineer could apply, WITHOUT quoting or naming the standard>", "gist": "<the situation above cut to one sentence>"}')


def records_text(records: Sequence[Record]) -> str:
    return "\n".join(f"- {r.gist} Ruling: {r.ruling}" for r in records)


def general_prompt(records: Sequence[Record]) -> str:
    return ("Rewrite these rulings as the fewest general rules that would have produced all of them. At most 120 words. Do not mention any project by name. "
            f"Reply with the rules only.\n\n{records_text(records)}")


def shown_text(arm: str, records: Sequence[Record], rules: str) -> str:
    """What the players of an arm are shown before a position."""
    if arm == "RAW" and records:
        return "Earlier rulings of the maintainer:\n" + records_text(records)
    if arm == "GENERAL" and rules:
        return "The maintainer's rules so far:\n" + rules
    return ""


# ---- pure: parsing
def json_object(text: str) -> dict[str, object] | None:
    """The outermost {...} of a reply, when it is a JSON object."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        value = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def words_of(value: object) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def parse_player(text: str) -> tuple[str, str] | None:
    """(choice, why), or None."""
    d = json_object(text)
    if d is None or d.get("choice") not in LETTERS:
        return None
    return str(d["choice"]), str(d.get("why", ""))


def parse_host(text: str) -> Ruling | None:
    d = json_object(text)
    if d is None or d.get("choice") not in LETTERS:
        return None
    ruling, gist = words_of(d.get("ruling")), words_of(d.get("gist"))
    return Ruling(str(d["choice"]), ruling, gist) if ruling and gist else None


def parse_rules(text: str) -> str | None:
    return words_of(text)


# ---- pure: order and counting
def order(ids: Sequence[str], seed: int) -> list[str]:
    out = list(ids)
    random.Random(seed).shuffle(out)
    return out


def third_of(index: int, total: int) -> int:
    """1, 2 or 3: which third of the sequence the 0-based index is in."""
    return index * 3 // total + 1


def majority(choices: Sequence[str]) -> str | None:
    letter, n = Counter(choices).most_common(1)[0]
    return letter if n * 2 > len(choices) else None


def event_of(choices: Sequence[str], host_choice: str) -> str:
    if len(set(choices)) > 1:
        return "escalation"
    return "rejection" if choices[0] != host_choice else "none"


# ---- effects
def claude_model(model: str) -> Model:
    """One fresh `claude -p` call with no tools. A failure of the command is waited out and asked again; a lasting one is raised."""
    def ask(prompt: str) -> Reply:
        cmd = ["claude", "-p", prompt, "--model", model, "--max-turns", "1", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
               "--disable-slash-commands", "--no-session-persistence", "--setting-sources", "", "--system-prompt", SYSTEM]
        last = ""
        for wait in (20, 60, 120, 300, 600, 0):
            with tempfile.TemporaryDirectory() as empty:
                try:
                    done = subprocess.run(cmd, cwd=empty, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, check=False)
                    printed = json.loads(done.stdout)
                    if done.returncode == 0 and not printed.get("is_error") and isinstance(printed.get("result"), str):
                        return Reply(printed["result"], float(printed.get("total_cost_usd") or 0), tuple(sorted(printed.get("modelUsage") or {})))
                    last = f"exit {done.returncode}: {str(printed.get('result'))[:300]}"
                except (subprocess.TimeoutExpired, ValueError) as e:
                    last = f"{type(e).__name__}: {str(e)[:200]}"
            print(f"call failed ({last}); waiting {wait}s", file=sys.stderr, flush=True)
            time.sleep(wait)
        raise RuntimeError(f"the claude command kept failing: {last}")
    return ask


def ask(model: Model, prompt: str, parse: Callable[[str], T | None], meter: Meter) -> T | None:
    """The parsed reply; asked again up to twice when it does not parse; None when it never does (a broken call)."""
    for _ in range(TRIES):
        reply = model(prompt)
        meter.calls += 1
        meter.cost_usd += reply.cost_usd
        meter.models.update(reply.models)
        if (value := parse(reply.text)) is not None:
            return value
        meter.unparsed += 1
        print(f"unparsed reply: {reply.text[:200]!r}", file=sys.stderr, flush=True)
    return None


@dataclass(frozen=True)
class State:
    records: tuple[Record, ...] = ()
    rules: str = ""


def step(arm: str, state: State, p: Position, standard: str, model: Model, meter: Meter) -> tuple[State, dict[str, object]]:
    """One position: three players, the host, and what is kept. Returns the new state and the log line."""
    shown = shown_text(arm, state.records, state.rules)
    prompt = player_prompt(shown, p)
    with ThreadPoolExecutor(3) as pool:
        meters = [Meter() for _ in range(3)]
        players = list(pool.map(lambda m: ask(model, prompt, parse_player, m), meters))
    for m in meters:
        meter.calls += m.calls
        meter.cost_usd += m.cost_usd
        meter.models |= m.models
        meter.unparsed += m.unparsed
    line: dict[str, object] = {"shown": shown, "shown_words": len(shown.split())}
    answers = [a for a in players if a is not None]
    if len(answers) < 3:
        return state, line | {"event": "broken", "broken": "player"}
    choices = [c for c, _ in answers]
    line |= {"choices": choices, "whys": [w for _, w in answers], "majority": majority(choices)}
    host = ask(model, host_prompt(standard, p), parse_host, meter)
    if host is None:
        return state, line | {"event": "broken", "broken": "host"}
    event = event_of(choices, host.choice)
    line |= {"event": event, "host": asdict(host)}
    if event == "none":
        return state, line
    records = (*state.records, Record(host.gist, host.ruling))
    rules = state.rules
    if arm == "GENERAL":
        new = ask(model, general_prompt(records), parse_rules, meter)
        rules = new if new is not None else rules
        line |= {"rules_after": rules, "rules_words": len(rules.split()), "rewrite_broken": new is None}
    return State(records, rules), line


def play(arm: str, seed: int, positions: Sequence[Position], keys: dict[str, Key], standard: str, model: Model, write: Callable[[dict[str, object]], None]) -> None:
    """One game: the positions in the order of the seed; a line per position, then one line that ends the game."""
    by_id = {p.id: p for p in positions}
    state, meter, met = State(), Meter(), Counter[int | str]()
    for index, pid in enumerate(order([p.id for p in positions], seed)):
        key = keys[pid]
        met[key.tests] += 1
        state, line = step(arm, state, by_id[pid], standard, model, meter)
        host = line.get("host")
        write({"arm": arm, "seed": seed, "index": index, "third": third_of(index, len(positions)), "id": pid, "tests": key.tests, "fits": key.fits,
               "occurrence": met[key.tests], "majority_fits": line.get("majority") == key.fits,
               "host_fits": host["choice"] == key.fits if isinstance(host, dict) else None} | line)
    write({"arm": arm, "seed": seed, "end": True, "shown_at_end": shown_text(arm, state.records, state.rules), "rules": state.rules,
           "records": [asdict(r) for r in state.records], "calls": meter.calls, "cost_usd": meter.cost_usd, "models": sorted(meter.models), "unparsed": meter.unparsed})


# ---- loading
def load(folder: pathlib.Path) -> tuple[list[Position], dict[str, Key], str]:
    positions = [Position(**p) for p in json.loads((folder / "positions.json").read_text())]
    keys = {i: Key(**k) for i, k in json.loads((folder / "key.json").read_text()).items()}
    return positions, keys, (folder / "STANDARD.md").read_text()


def check(positions: Sequence[Position], keys: dict[str, Key], standard: str, model: Model) -> dict[str, object]:
    meter = Meter()
    with ThreadPoolExecutor(5) as pool:
        meters = [Meter() for _ in positions]
        answers = list(pool.map(lambda pm: ask(model, host_prompt(standard, pm[0]), parse_host, pm[1]), zip(positions, meters)))
    for m in meters:
        meter.calls += m.calls
        meter.cost_usd += m.cost_usd
        meter.models |= m.models
    rows = [{"id": p.id, "tests": keys[p.id].tests, "fits": keys[p.id].fits, "picked": a.choice if a else None, "ruling": a.ruling if a else None,
             "ok": bool(a) and a.choice == keys[p.id].fits} for p, a in zip(positions, answers)]
    return {"standard_ok": sum(bool(r["ok"]) for r in rows if r["tests"] != "plain"), "plain_ok": sum(bool(r["ok"]) for r in rows if r["tests"] == "plain"),
            "failed": [r["id"] for r in rows if not r["ok"]], "calls": meter.calls, "cost_usd": meter.cost_usd, "models": sorted(meter.models), "rows": rows}


def main(argv: list[str]) -> int:
    match argv:
        case ["check", out]:
            result = check(*load(HERE), claude_model(MODEL))
            pathlib.Path(out).write_text(json.dumps(result, indent=1) + "\n")
            print({k: v for k, v in result.items() if k != "rows"})
        case ["game", arm, seed, out] if arm in ARMS:
            with open(out, "w") as log:
                def write(line: dict[str, object]) -> None:
                    log.write(json.dumps(line) + "\n")
                    log.flush()
                    print(arm, seed, line.get("index", "end"), line.get("id", ""), line.get("event", ""), line.get("choices", ""), flush=True)
                play(arm, int(seed), *load(HERE), claude_model(MODEL), write)
        case ["summary", folder]:
            from summary import summarize      # the counting of the logs, in its own file
            summarize(pathlib.Path(folder))
        case _:
            print(__doc__)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
