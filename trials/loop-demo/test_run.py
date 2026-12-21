"""Tests with a scripted fake model; no paid call. Run: python3 -m unittest -v (in this folder)."""
import json
import pathlib
import tempfile
import unittest

import run
import summary

P = run.Position("x", "A situation.", {"A": "one", "B": "two", "C": "three"})
HOST_A = json.dumps({"choice": "A", "ruling": "Do one.", "gist": "A thing happened."})


def fake(players: list[str], host: str = HOST_A, rules: str = "Rule one.", seen: list[str] | None = None) -> run.Model:
    """Players answer the given replies in turn, round and round; the host and the rewriter always the same."""
    turn = iter(range(10**6))

    def ask(prompt: str) -> run.Reply:
        if seen is not None:
            seen.append(prompt)
        if prompt.startswith("You are the maintainer"):
            return run.Reply(host, 0.01, ("m",))
        if prompt.startswith("Rewrite these"):
            return run.Reply(rules, 0.01, ("m",))
        return run.Reply(players[next(turn) % len(players)], 0.01, ("m",))
    return ask


def says(letter: str) -> str:
    return json.dumps({"choice": letter, "why": "because"})


class Pure(unittest.TestCase):
    def test_parse(self) -> None:
        self.assertEqual(run.parse_player('```json\n{"choice": "B", "why": "w"}\n```'), ("B", "w"))
        for bad in ("", "B", '{"choice": "D"}', "[1]", "{not json}"):
            self.assertIsNone(run.parse_player(bad))
        self.assertIsNone(run.parse_host('{"choice": "A", "ruling": "", "gist": "g"}'))
        self.assertEqual(run.parse_host(HOST_A), run.Ruling("A", "Do one.", "A thing happened."))

    def test_shown(self) -> None:
        records = (run.Record("G.", "R."),)
        self.assertEqual(run.shown_text("NONE", records, "x"), "")
        self.assertEqual(run.shown_text("RAW", (), ""), "")
        self.assertIn("Earlier rulings of the maintainer:\n- G. Ruling: R.", run.shown_text("RAW", records, ""))
        self.assertEqual(run.shown_text("GENERAL", records, "x"), "The maintainer's rules so far:\nx")

    def test_order_thirds_events(self) -> None:
        ids = [str(i) for i in range(30)]
        self.assertEqual(run.order(ids, 1), run.order(ids, 1))
        self.assertNotEqual(run.order(ids, 1), run.order(ids, 2))
        self.assertEqual(sorted(run.order(ids, 3)), sorted(ids))
        self.assertEqual([run.third_of(i, 30) for i in (0, 9, 10, 19, 20, 29)], [1, 1, 2, 2, 3, 3])
        self.assertEqual(run.event_of(["A", "A", "B"], "A"), "escalation")
        self.assertEqual(run.event_of(["B", "B", "B"], "A"), "rejection")
        self.assertEqual(run.event_of(["A", "A", "A"], "A"), "none")
        self.assertIsNone(run.majority(["A", "B", "C"]))

    def test_the_players_never_see_the_standard(self) -> None:
        seen: list[str] = []
        run.step("RAW", run.State((run.Record("G.", "R."),)), P, "SECRET", fake([says("B")], seen=seen), run.Meter())
        self.assertEqual([("SECRET" in s) for s in seen], [False, False, False, True])


class Loop(unittest.TestCase):
    def test_step(self) -> None:
        for players, event, kept in (([says("A")], "none", 0), ([says("B")], "rejection", 1), ([says("A"), says("A"), says("B")], "escalation", 1)):
            state, line = run.step("RAW", run.State(), P, "S", fake(players), run.Meter())
            self.assertEqual((line["event"], len(state.records)), (event, kept))

    def test_broken_after_three_tries(self) -> None:
        meter = run.Meter()
        state, line = run.step("RAW", run.State(), P, "S", fake(["nope"]), meter)
        self.assertEqual((line["event"], meter.calls, state.records), ("broken", 9, ()))
        _, line = run.step("RAW", run.State(), P, "S", fake([says("B")], host="nope"), run.Meter())
        self.assertEqual(line["broken"], "host")

    def test_game_and_summary(self) -> None:
        positions, keys, standard = run.load(run.HERE)
        with tempfile.TemporaryDirectory() as tmp:
            for arm in run.ARMS:
                lines: list[dict[str, object]] = []
                run.play(arm, 1, positions, keys, standard, fake([says("B")]), lines.append)
                self.assertEqual(len(lines), 31)
                (pathlib.Path(tmp) / f"{arm}-1.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))
                end = lines[-1]
                self.assertEqual(len(end["records"]), 30)      # B against a host that says A: all rejections
                self.assertEqual(bool(end["shown_at_end"]), arm != "NONE")
            summary.summarize(pathlib.Path(tmp))
            t = json.loads((pathlib.Path(tmp) / "summary.json").read_text())
            self.assertEqual(sum(c["rejections"] for c in t["RAW"]["standard_by_third"].values()), 24)
            self.assertEqual([t["RAW"]["standard_by_occurrence"][k]["n"] for k in "123"], [8, 8, 8])
            self.assertEqual(t["NONE"]["plain_needed_by_game"], {"1": 6})


class Positions(unittest.TestCase):
    def test_shape(self) -> None:
        positions, keys, _ = run.load(run.HERE)
        self.assertEqual(len(positions), 30)
        for p in positions:
            self.assertTrue(80 <= len(p.situation.split()) <= 120, p.id)
            self.assertEqual(sorted(p.options), ["A", "B", "C"])
        tests = [k.tests for k in keys.values()]
        self.assertEqual([tests.count(i) for i in range(1, 9)], [3] * 8)
        self.assertEqual(tests.count("plain"), 6)


if __name__ == "__main__":
    unittest.main()
