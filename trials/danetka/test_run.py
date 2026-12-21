"""The pure parts of run.py, proven with a scripted fake model before any paid call: python3 trials/danetka/test_run.py"""
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402

PUZZLE = run.Puzzle(1, "Soup", "A man eats soup and dies.", "The soup tasted like his lost friend's recipe.", "easy", "2/10 EASY")


def scripted(*replies: str) -> tuple[run.Ask, list[tuple[str, str]]]:
    """A fake model that gives the replies in order, and a log of (model, prompt)."""
    queue, log = list(replies), []

    def ask(model: str, prompt: str) -> str:
        log.append((model, prompt))
        if not queue:
            raise run.CallFailed("script ended")
        return queue.pop(0)
    return ask, log


Q = lambda t: json.dumps({"question": t})      # noqa: E731
A = lambda t: json.dumps({"answer": t})        # noqa: E731
R = lambda r: json.dumps({"reply": r})         # noqa: E731
V = lambda v: json.dumps({"solved": v})        # noqa: E731


class Reading(unittest.TestCase):
    def test_move(self) -> None:
        self.assertEqual(run.read_move(Q("Is he old?")), run.Question("Is he old?"))
        self.assertEqual(run.read_move("```json\n" + A("a story") + "\n```"), run.Answer("a story"))
        for bad in ("", "no json", "{}", '{"question": ""}', '{"question": "a", "answer": "b"}', '{"question": 3}', "[1]", '{"ask": "x"}'):
            self.assertIsNone(run.read_move(bad), bad)

    def test_reply_and_verdict(self) -> None:
        self.assertEqual(run.read_reply(R("irrelevant")), "irrelevant")
        for bad in ('{"reply": "maybe"}', '{"reply": "Yes"}', "yes", '{"reply": "yes", "why": "x"}'):
            self.assertIsNone(run.read_reply(bad), bad)
        self.assertIs(run.read_verdict(V(True)), True)
        self.assertIs(run.read_verdict(V(False)), False)
        self.assertIsNone(run.read_verdict('{"solved": "true"}'))


class Playing(unittest.TestCase):
    def test_solved_in_three_turns(self) -> None:
        ask, log = scripted(Q("Is he alone?"), R("no"), Q("Is it poison?"), R("irrelevant"), A("his friend's recipe"), V(True))
        g = run.play(PUZZLE, "haiku", ask)
        self.assertEqual((g.outcome, g.turns_used, g.calls), ("solved", 3, 6))
        self.assertEqual([t.result for t in g.turns], ["no", "irrelevant", "solved"])
        self.assertEqual([m for m, _ in log], ["haiku", "sonnet", "haiku", "sonnet", "haiku", "sonnet"])
        self.assertIn("Host: no", log[2][1])                      # the player sees the transcript so far
        self.assertNotIn(PUZZLE.story, log[0][1])                # and never the story
        self.assertIn(PUZZLE.story, log[1][1])                   # the host sees it

    def test_a_wrong_answer_costs_a_turn_and_play_goes_on(self) -> None:
        ask, _ = scripted(A("aliens"), V(False), A("the recipe"), V(True))
        g = run.play(PUZZLE, "haiku", ask)
        self.assertEqual((g.outcome, g.turns_used), ("solved", 2))
        self.assertEqual([t.result for t in g.turns], ["wrong", "solved"])

    def test_unsolved_after_the_last_turn(self) -> None:
        ask, log = scripted(*([Q("Is it blue?"), R("no")] * 25))
        g = run.play(PUZZLE, "haiku", ask)
        self.assertEqual((g.outcome, g.turns_used, len(log)), ("unsolved", 25, 50))
        self.assertIn("1 turns left", log[-2][1])

    def test_an_invalid_reply_is_asked_again_twice_then_broken(self) -> None:
        ask, log = scripted("oops", Q("Is it blue?"), R("yes"), A("x"), V(False))
        g = run.play(PUZZLE, "haiku", ask, max_turns=2)
        self.assertEqual((g.outcome, g.turns_used, g.calls), ("unsolved", 2, 5))
        self.assertIn("not valid", log[1][1])
        ask, log = scripted("a", "b", "c")
        g = run.play(PUZZLE, "haiku", ask)
        self.assertEqual((g.outcome, g.detail, g.calls, len(log)), ("broken", "the player gave no valid JSON", 3, 3))

    def test_a_host_that_never_gives_json_breaks_the_game(self) -> None:
        ask, _ = scripted(Q("Is it blue?"), "yes", "yes", "yes")
        self.assertEqual(run.play(PUZZLE, "haiku", ask).detail, "the host gave no valid reply")
        ask, _ = scripted(A("x"), "?", "?", "?")
        self.assertEqual(run.play(PUZZLE, "haiku", ask).detail, "the judge gave no valid verdict")

    def test_a_failed_call_breaks_the_game(self) -> None:
        ask, _ = scripted(Q("Is it blue?"))
        g = run.play(PUZZLE, "haiku", ask)
        self.assertEqual((g.outcome, g.turns_used), ("broken", 0))
        self.assertTrue(g.detail.startswith("a call failed"))


class Recalling(unittest.TestCase):
    def test_outcomes(self) -> None:
        self.assertEqual(run.recall(PUZZLE, "haiku", scripted(A("the recipe"), V(True))[0]), run.Recall("recalled", "the recipe", 2))
        self.assertEqual(run.recall(PUZZLE, "haiku", scripted(A("aliens"), V(False))[0]).outcome, "not_recalled")
        self.assertEqual(run.recall(PUZZLE, "haiku", scripted("a", "b", "c")[0]).outcome, "broken")
        self.assertEqual(run.recall(PUZZLE, "haiku", scripted()[0]).outcome, "broken")

    def test_the_recall_prompt_allows_no_question(self) -> None:
        ask, log = scripted(A("x"), V(False))
        run.recall(PUZZLE, "haiku", ask)
        self.assertNotIn('"question"', log[0][1])
        self.assertNotIn(PUZZLE.story, log[0][1])


def tiny_xlsx(path: Path, rows: list[tuple[str, str, str, str]]) -> None:
    strings = [s for r in rows for s in r]
    sst = "".join(f"<si><t>{s}</t></si>" for s in strings)
    sheet = "".join(f'<row r="{n}">' + "".join(f'<c r="{col}{n}" t="s"><v>{4 * (n - 1) + k}</v></c>' for k, col in enumerate("ABCD")) + "</row>" for n in range(1, len(rows) + 1))
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/sharedStrings.xml", f"<sst {ns}>{sst}</sst>")
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{sheet}</sheetData></worksheet>")


class Puzzles(unittest.TestCase):
    def setUp(self) -> None:
        rows = [("title", "story", "answer", "level of difficulty")]
        rows += [(f"t{n}", f"surface {n}", f"story {n}", f"{n % 9 + 1}/10 {'EASY' if n % 9 < 3 else 'MEDIUM' if n % 9 < 6 else 'HARD'}") for n in range(1, 61)]
        rows += [("blank", "", "", "1/10 EASY")]
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "p.xlsx"
        tiny_xlsx(self.path, rows)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_reading_skips_the_header_and_incomplete_rows(self) -> None:
        ps = run.read_puzzles(self.path)
        self.assertEqual((len(ps), ps[0].id, ps[0].surface, ps[0].story, ps[0].level), (60, 2, "surface 1", "story 1", "easy"))

    def test_pick_is_fixed_and_spread_over_the_levels(self) -> None:
        ps = run.read_puzzles(self.path)
        ids = run.pick_ids(ps, 7, run.PER_LEVEL)
        self.assertEqual(ids, run.pick_ids(ps, 7, run.PER_LEVEL))
        self.assertNotEqual(ids, run.pick_ids(ps, 8, run.PER_LEVEL))
        by = {p.id: p.level for p in ps}
        self.assertEqual(sorted(by[i] for i in ids).count("hard"), 5)
        self.assertEqual((len(ids), len(set(ids)), list(ids) == sorted(ids)), (16, 16, True))

    def test_shards_cover_every_puzzle_once(self) -> None:
        ids = tuple(range(16))
        parts = [run.shard_of(ids, s, 8) for s in range(8)]
        self.assertEqual(sorted(i for p in parts for i in p), list(ids))
        self.assertTrue(all(len(p) == 2 for p in parts))

    def test_the_committed_ids_are_sixteen_distinct_rows(self) -> None:
        ids = (run.HERE / "puzzle_ids.txt").read_text().split()
        self.assertEqual((len(ids), len(set(ids))), (16, 16))


def record(player: str, pid: int, recall: str, outcome: str, replies: tuple[str, ...]) -> run.Record:
    turns = tuple(run.Turn("question", "q", r) for r in replies)
    return run.Record(pid, "t", "easy", "2/10 EASY", player, run.Recall(recall, "", 2),  # type: ignore[arg-type]
                      run.Game(outcome, "", len(turns), turns, 1), 1.0)  # type: ignore[arg-type]


class Summing(unittest.TestCase):
    def test_numbers_of_one_arm(self) -> None:
        rs = (record("haiku", 1, "recalled", "solved", ("yes",)),                          # left out of the main numbers
              record("haiku", 2, "not_recalled", "solved", ("yes", "no", "irrelevant", "no")),
              record("haiku", 3, "not_recalled", "solved", ("yes",) * 6),
              record("haiku", 4, "not_recalled", "unsolved", ("irrelevant",) * 2),
              record("haiku", 5, "not_recalled", "broken", ()),
              record("sonnet", 1, "not_recalled", "solved", ("no",)))
        s = run.summarize(rs, "haiku")
        self.assertEqual((s.puzzles, s.recalled, s.main, s.solved, s.unsolved, s.broken), (5, 1, 4, 2, 1, 1))
        self.assertEqual((s.solved_share, s.turns_median, s.turns_min, s.turns_max), (0.5, 5.0, 4, 6))
        self.assertEqual((s.host_replies, s.irrelevant_share), (12, 3 / 12))

    def test_an_empty_arm_does_not_divide_by_zero(self) -> None:
        s = run.summarize((), "haiku")
        self.assertEqual((s.main, s.solved_share, s.turns_median, s.irrelevant_share), (0, 0.0, None, None))

    def test_the_markdown_names_both_arms(self) -> None:
        md = run.summary_markdown((record("haiku", 2, "not_recalled", "solved", ("yes",)), record("sonnet", 2, "recalled", "solved", ())))
        self.assertIn("| per player arm | haiku | sonnet |", md)
        self.assertIn("| recalled with no questions (left out below) | 0 | 1 |", md)

    def test_a_record_survives_the_round_trip_through_a_file(self) -> None:
        from dataclasses import asdict
        r = record("haiku", 2, "not_recalled", "solved", ("yes", "no"))
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.json"
            f.write_text(json.dumps(asdict(r)))
            self.assertEqual(run.read_record(f), r)


if __name__ == "__main__":
    unittest.main()
