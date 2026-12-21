import json
import pathlib
import unittest

import learn

HERE = pathlib.Path(__file__).resolve().parent


def fake(broken: int):
    """A model that writes, reviews preference `broken` as broken, and rewrites."""
    def ask(prompt: str) -> learn.first.Reply:
        if prompt.startswith("You are the maintainer of a software project"):
            rows = [{"preference": p, "verdict": "broken" if p == broken else "kept", "evidence": "x"} for p in learn.PREFERENCES]
            return learn.first.Reply(json.dumps({"verdicts": rows, "ruling": "Do the thing.", "gist": "A task."}))
        if prompt.startswith("Rewrite these rulings"):
            return learn.first.Reply("One rule.")
        return learn.first.Reply("code")
    return ask


class Test(unittest.TestCase):
    def test_inputs(self):
        inputs = learn.load(HERE)
        self.assertEqual(24, len(inputs.tasks))
        self.assertEqual([8, 8, 8], [list(inputs.targets.values()).count(p) for p in learn.PREFERENCES])
        for t in inputs.tasks:
            self.assertTrue(80 <= len(t.brief.split()) <= 140, t.id)

    def test_standard_is_copied(self):
        whole = (HERE.parent / "STANDARD.md").read_text()
        for line in (HERE / "STANDARD-3.md").read_text().splitlines():
            self.assertIn(line.split(". ", 1)[-1] if line[:1].isdigit() else line, whole)

    def test_game_keeps_rulings_only_on_rejection(self):
        inputs = learn.load(HERE)
        lines: list[dict[str, object]] = []
        learn.play("GENERAL", 1, inputs, (), (), fake(1), lines.append)
        self.assertEqual(8, sum(x["rejected"] for x in lines[:-1]))
        self.assertEqual(8, len(lines[-1]["records"]))
        self.assertEqual("One rule.", lines[-1]["rules"])
        self.assertEqual("", lines[0]["shown"])

    def test_placebo_shows_as_many_as_raw_had(self):
        inputs = learn.load(HERE)
        placebo = tuple(learn.first.Record(f"g{i}", f"r{i}") for i in range(24))
        lines: list[dict[str, object]] = []
        learn.play("PLACEBO", 1, inputs, placebo, [min(i, 3) for i in range(24)], fake(1), lines.append)
        self.assertEqual([0, 1, 2, 3, 3], [x["shown"].count("Ruling:") for x in lines[:5]])


if __name__ == "__main__":
    unittest.main()
