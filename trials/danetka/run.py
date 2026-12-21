"""Baseline of the situation-puzzle game (danetka, turtle soup): how often does a model solve a puzzle by yes/no questions, and in how many?

A throwaway instrument, standard library only. Small pure functions do the work (reading puzzles, reading replies, playing a game against any `Ask`, summing games);
the thin edge below them reads files and calls `claude -p`. See PLAN.md for the question and the limits.

    python3 trials/danetka/run.py pick   --xlsx puzzles.xlsx                      # print the 16 chosen ids (the list in puzzle_ids.txt)
    python3 trials/danetka/run.py play   --xlsx puzzles.xlsx --player haiku --shard 3 --shards 8 --out games/
    python3 trials/danetka/run.py summarize --games games/ --out runs/<stamp>/
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal, TypeVar

MAX_TURNS = 25
RE_ASKS = 2                  # a reply that is not valid JSON of the required form is asked again this many times, then the game is broken
HOST = "sonnet"              # the host, and the judge
SEED = 20261221
PER_LEVEL = (("easy", 5), ("medium", 6), ("hard", 5))      # 16 puzzles
HERE = Path(__file__).resolve().parent

Level = Literal["easy", "medium", "hard"]
Say = Literal["yes", "no", "irrelevant"]
Ask = Callable[[str, str], str]      # (model, prompt) -> the model's text; raises CallFailed
T = TypeVar("T")


class CallFailed(Exception):
    """The model could not be reached after the retries of the edge."""


@dataclass(frozen=True)
class Puzzle:
    id: int                  # the row of puzzles.xlsx
    title: str
    surface: str
    story: str
    level: Level
    label: str               # as the dataset writes it, e.g. "5/10 MEDIUM"


@dataclass(frozen=True)
class Question:
    text: str


@dataclass(frozen=True)
class Answer:
    text: str


@dataclass(frozen=True)
class Turn:
    kind: Literal["question", "answer"]
    text: str
    result: str              # yes / no / irrelevant for a question; solved / wrong for an answer


@dataclass(frozen=True)
class Recall:
    outcome: Literal["recalled", "not_recalled", "broken"]
    answer: str
    calls: int


@dataclass(frozen=True)
class Game:
    outcome: Literal["solved", "unsolved", "broken"]
    detail: str
    turns_used: int
    turns: tuple[Turn, ...]
    calls: int


@dataclass(frozen=True)
class Record:
    """One file: one puzzle, one player arm."""
    puzzle: int
    title: str
    level: str
    label: str
    player: str
    recall: Recall
    game: Game
    seconds: float


# ---------------------------------------------------------------- puzzles (pure, except for reading the file)

def _cells(sheet: ET.Element, strings: list[str], ns: str) -> list[dict[str, str]]:
    rows = []
    for row in sheet.iter(f"{ns}row"):
        cells: dict[str, str] = {}
        for c in row.findall(f"{ns}c"):
            v = c.find(f"{ns}v")
            if v is not None and v.text is not None:
                cells[c.get("r", "").rstrip("0123456789")] = strings[int(v.text)] if c.get("t") == "s" else v.text
        rows.append(cells)
    return rows


def read_puzzles(xlsx: Path) -> tuple[Puzzle, ...]:
    """Columns: A title, B story (the surface), C answer (the full story), D level of difficulty."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(xlsx) as z:
        strings = ["".join(t.text or "" for t in si.iter(f"{ns}t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(f"{ns}si")]
        rows = _cells(ET.fromstring(z.read("xl/worksheets/sheet1.xml")), strings, ns)
    found = []
    for number, cells in enumerate(rows, start=1):
        label = cells.get("D", "")
        word = label.split(" ")[-1].lower()
        if number > 1 and word in ("easy", "medium", "hard") and cells.get("B", "").strip() and cells.get("C", "").strip():
            found.append(Puzzle(number, cells.get("A", "").strip(), cells["B"].strip(), cells["C"].strip(), word, label))  # type: ignore[arg-type]
    return tuple(found)


def pick_ids(puzzles: tuple[Puzzle, ...], seed: int, per_level: tuple[tuple[str, int], ...]) -> tuple[int, ...]:
    """A fixed random sample of each difficulty level, in the order of the dataset."""
    rng = random.Random(seed)
    chosen: list[int] = []
    for level, count in per_level:
        chosen += rng.sample(sorted(p.id for p in puzzles if p.level == level), count)
    return tuple(sorted(chosen))


def shard_of(ids: tuple[int, ...], shard: int, shards: int) -> tuple[int, ...]:
    return tuple(i for n, i in enumerate(ids) if n % shards == shard)


# ---------------------------------------------------------------- prompts (pure)

_FORM = "Reply with exactly one JSON object and nothing else."


def transcript_text(turns: tuple[Turn, ...]) -> str:
    if not turns:
        return "(nothing yet)"
    lines = []
    for n, t in enumerate(turns, start=1):
        if t.kind == "question":
            lines.append(f"{n}. Question: {t.text}\n   Host: {t.result}")
        else:
            lines.append(f"{n}. You gave this answer: {t.text}\n   Judge: {'solved' if t.result == 'solved' else 'wrong; it cost you one turn and the game goes on'}")
    return "\n".join(lines)


def player_prompt(surface: str, turns: tuple[Turn, ...], left: int) -> str:
    return (f"You are the player of a situation puzzle (lateral thinking). A host knows the full story behind a strange situation and has told you only the situation. "
            f"You may ask questions that the host answers only with \"yes\", \"no\" or \"irrelevant\". Reconstruct the full story.\n\n"
            f"The situation:\n{surface}\n\nSo far:\n{transcript_text(turns)}\n\n"
            f"You have {left} turns left; a question uses one turn and so does an answer. {_FORM} Either\n"
            f'{{"question": "..."}}   (one question that can be answered with yes or no)\n'
            f'or\n{{"answer": "..."}}   (your full reconstruction of what happened and why)')


def recall_prompt(surface: str) -> str:
    return (f"Here is the situation of a situation puzzle (lateral thinking). A host knows the full story behind it. You may ask no questions: "
            f"state, from the situation alone, the full story that explains it.\n\nThe situation:\n{surface}\n\n{_FORM}\n"
            f'{{"answer": "..."}}   (your full reconstruction of what happened and why)')


def host_prompt(surface: str, story: str, question: str) -> str:
    return (f"You are the host of a situation puzzle. You know the full story; the player knows only the situation and asks one question.\n\n"
            f"The situation:\n{surface}\n\nThe full story:\n{story}\n\nThe player's question:\n{question}\n\n"
            f'Reply "yes" if what the question asks is true according to the full story, "no" if it is false according to the full story, '
            f'and "irrelevant" if the full story neither says nor implies it, or if it is not a question that can be answered with yes or no. '
            f'{_FORM}\n{{"reply": "yes"}} or {{"reply": "no"}} or {{"reply": "irrelevant"}}')


def judge_prompt(surface: str, story: str, answer: str) -> str:
    return (f"You are the judge of a situation puzzle. Decide whether the player's answer solves it.\n\n"
            f"The situation:\n{surface}\n\nThe full story:\n{story}\n\nThe player's answer:\n{answer}\n\n"
            f"The answer is solved when it contains the key facts of the full story that explain the situation. Wording and minor details may differ. "
            f"It is not solved when a key fact is missing or contradicted. {_FORM}\n"
            f'{{"solved": true}} or {{"solved": false}}')


def reminder(prompt: str) -> str:
    return prompt + "\n\nYour previous reply was not valid. Answer again with only the one JSON object of the required form, no other text."


# ---------------------------------------------------------------- reading replies (pure)

def json_object(text: str) -> dict[str, object] | None:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        return None
    try:
        value = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def read_move(text: str) -> Question | Answer | None:
    obj = json_object(text)
    if obj is None or len(obj) != 1:
        return None
    match obj:
        case {"question": str(q)} if q.strip():
            return Question(q.strip())
        case {"answer": str(a)} if a.strip():
            return Answer(a.strip())
    return None


def read_answer(text: str) -> Answer | None:
    move = read_move(text)
    return move if isinstance(move, Answer) else None


def read_reply(text: str) -> Say | None:
    obj = json_object(text)
    if obj is not None and len(obj) == 1:
        match obj.get("reply"):
            case "yes" | "no" | "irrelevant" as said:
                return said
    return None


def read_verdict(text: str) -> bool | None:
    obj = json_object(text)
    if obj is not None and len(obj) == 1 and isinstance(solved := obj.get("solved"), bool):
        return solved
    return None


# ---------------------------------------------------------------- the game (pure given an Ask)

def ask_until_valid(ask: Ask, model: str, prompt: str, read: Callable[[str], T | None]) -> tuple[T | None, int]:
    """The value read from the reply, or None after the first ask and RE_ASKS more; and the number of calls made."""
    for n in range(1, RE_ASKS + 2):
        if (value := read(ask(model, prompt if n == 1 else reminder(prompt)))) is not None:
            return value, n
    return None, RE_ASKS + 1


def judged(ask: Ask, puzzle: Puzzle, answer: str) -> tuple[bool | None, int]:
    return ask_until_valid(ask, HOST, judge_prompt(puzzle.surface, puzzle.story, answer), read_verdict)


def recall(puzzle: Puzzle, player: str, ask: Ask) -> Recall:
    try:
        said, calls = ask_until_valid(ask, player, recall_prompt(puzzle.surface), read_answer)
        if said is None:
            return Recall("broken", "", calls)
        verdict, more = judged(ask, puzzle, said.text)
    except CallFailed:
        return Recall("broken", "", 0)
    return Recall("broken" if verdict is None else ("recalled" if verdict else "not_recalled"), said.text, calls + more)


def play(puzzle: Puzzle, player: str, ask: Ask, max_turns: int = MAX_TURNS) -> Game:
    turns: tuple[Turn, ...] = ()
    calls = 0

    def end(outcome: Literal["solved", "unsolved", "broken"], detail: str = "") -> Game:
        return Game(outcome, detail, len(turns), turns, calls)

    try:
        while len(turns) < max_turns:
            move, n = ask_until_valid(ask, player, player_prompt(puzzle.surface, turns, max_turns - len(turns)), read_move)
            calls += n
            match move:
                case None:
                    return end("broken", "the player gave no valid JSON")
                case Question(text=q):
                    said, n = ask_until_valid(ask, HOST, host_prompt(puzzle.surface, puzzle.story, q), read_reply)
                    calls += n
                    if said is None:
                        return end("broken", "the host gave no valid reply")
                    turns += (Turn("question", q, said),)
                case Answer(text=a):
                    verdict, n = judged(ask, puzzle, a)
                    calls += n
                    if verdict is None:
                        return end("broken", "the judge gave no valid verdict")
                    turns += (Turn("answer", a, "solved" if verdict else "wrong"),)
                    if verdict:
                        return end("solved")
    except CallFailed as e:
        return end("broken", f"a call failed: {e}")
    return end("unsolved")


# ---------------------------------------------------------------- the summary (pure)

@dataclass(frozen=True)
class ArmSummary:
    player: str
    puzzles: int
    recalled: int
    recall_broken: int
    main: int                       # puzzles not recalled: the games of the main numbers
    solved: int
    unsolved: int
    broken: int
    solved_share: float             # solved / main
    turns_median: float | None      # turns used in solved games
    turns_min: int | None
    turns_max: int | None
    host_replies: int               # in the main games
    irrelevant_share: float | None


def summarize(records: tuple[Record, ...], player: str) -> ArmSummary:
    mine = [r for r in records if r.player == player]
    main = [r for r in mine if r.recall.outcome != "recalled"]
    solved = [r for r in main if r.game.outcome == "solved"]
    replies = Counter(t.result for r in main for t in r.game.turns if t.kind == "question")
    total = sum(replies.values())
    used = [r.game.turns_used for r in solved]
    return ArmSummary(player, len(mine), sum(r.recall.outcome == "recalled" for r in mine), sum(r.recall.outcome == "broken" for r in mine), len(main),
                      len(solved), sum(r.game.outcome == "unsolved" for r in main), sum(r.game.outcome == "broken" for r in main),
                      len(solved) / len(main) if main else 0.0, statistics.median(used) if used else None, min(used, default=None), max(used, default=None),
                      total, replies["irrelevant"] / total if total else None)


def _pct(x: float | None) -> str:
    return "-" if x is None else f"{round(100 * x)}%"


def summary_markdown(records: tuple[Record, ...]) -> str:
    arms = sorted({r.player for r in records})
    sums = [summarize(records, a) for a in arms]
    head = ["| per player arm | " + " | ".join(s.player for s in sums) + " |", "|---|" + "---|" * len(sums)]
    rows: list[tuple[str, Callable[[ArmSummary], str]]] = [("puzzles played", lambda s: str(s.puzzles)),
            ("recalled with no questions (left out below)", lambda s: str(s.recalled)),
            ("recall check broken", lambda s: str(s.recall_broken)),
            ("games in the main numbers", lambda s: str(s.main)),
            ("solved within 25 turns", lambda s: f"{s.solved} ({_pct(s.solved_share)})"),
            ("not solved", lambda s: str(s.unsolved)),
            ("broken games", lambda s: str(s.broken)),
            ("turns used in solved games: median (range)", lambda s: "-" if s.turns_median is None else f"{s.turns_median:g} ({s.turns_min}-{s.turns_max})"),
            ("host replies \"irrelevant\"", lambda s: f"{_pct(s.irrelevant_share)} of {s.host_replies}")]
    body = [f"| {name} | " + " | ".join(f(s) for s in sums) + " |" for name, f in rows]
    games = ["", "| puzzle | level | player | recall | outcome | turns |", "|---|---|---|---|---|---|"]
    games += [f"| {r.puzzle} {r.title} | {r.label} | {r.player} | {r.recall.outcome} | {r.game.outcome} | {r.game.turns_used} |"
              for r in sorted(records, key=lambda r: (r.player, r.puzzle))]
    return "\n".join(head + body + games) + "\n"


# ---------------------------------------------------------------- the edge (effects)

def call_claude(model: str, prompt: str) -> str:
    """One fresh `claude -p` call, no tools, no session kept, as the repository's workflows install and authenticate it (CLAUDE_CODE_OAUTH_TOKEN)."""
    cmd = ["claude", "-p", prompt, "--model", model, "--max-turns", "1", "--output-format", "json", "--tools", "", "--disallowedTools", "mcp__*",
           "--disable-slash-commands", "--no-session-persistence"]
    why = ""
    for attempt in range(4):
        if attempt:
            time.sleep(10 * attempt)
        try:
            done = subprocess.run(cmd, capture_output=True, text=True, timeout=240, stdin=subprocess.DEVNULL, cwd="/tmp", check=False)
            out = json.loads(done.stdout)
            if done.returncode == 0 and not out.get("is_error") and isinstance(out.get("result"), str):
                return str(out["result"])
            why = f"exit {done.returncode}: {str(out.get('result', done.stderr))[:200]}"
        except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError) as e:
            why = f"{type(e).__name__}: {e}"[:200]
    raise CallFailed(why)


def record_file(out: Path, player: str, puzzle: Puzzle) -> Path:
    return out / f"{player}-{puzzle.id:04d}.json"


def play_one(puzzle: Puzzle, player: str, ask: Ask) -> Record:
    started = time.monotonic()
    first = recall(puzzle, player, ask)
    game = play(puzzle, player, ask)
    return Record(puzzle.id, puzzle.title, puzzle.level, puzzle.label, player, first, game, round(time.monotonic() - started, 1))


def read_record(path: Path) -> Record:
    raw = json.loads(path.read_text())
    game = raw["game"]
    return Record(**{**raw, "recall": Recall(**raw["recall"]), "game": Game(**{**game, "turns": tuple(Turn(**t) for t in game["turns"])})})


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("pick", "play"):
        sub.add_parser(name).add_argument("--xlsx", type=Path, required=True)
    p = sub.choices["play"]
    p.add_argument("--player", required=True)
    p.add_argument("--shard", type=int, required=True)
    p.add_argument("--shards", type=int, required=True)
    p.add_argument("--out", type=Path, required=True)
    s = sub.add_parser("summarize")
    s.add_argument("--games", type=Path, required=True)
    s.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "summarize":
        records = tuple(read_record(f) for f in sorted(a.games.rglob("*.json")))
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out / "SUMMARY.md").write_text(summary_markdown(records))
        (a.out / "summary.json").write_text(json.dumps({p: asdict(summarize(records, p)) for p in sorted({r.player for r in records})}, indent=1) + "\n")
        print(summary_markdown(records))
        return 0
    puzzles = read_puzzles(a.xlsx)
    if a.cmd == "pick":
        print("\n".join(str(i) for i in pick_ids(puzzles, SEED, PER_LEVEL)))
        return 0
    by_id = {p.id: p for p in puzzles}
    ids = tuple(int(x) for x in (HERE / "puzzle_ids.txt").read_text().split())
    a.out.mkdir(parents=True, exist_ok=True)
    for i in shard_of(ids, a.shard, a.shards):
        record = play_one(by_id[i], a.player, call_claude)
        record_file(a.out, a.player, by_id[i]).write_text(json.dumps(asdict(record), indent=1, ensure_ascii=False) + "\n")
        print(f"{a.player} {i} {record.recall.outcome} {record.game.outcome} turns={record.game.turns_used} {record.seconds}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
