"""Tests with a scripted fake model; no paid call. Run: python3 -m unittest -v (in this folder)."""
import json
import unittest

import write

T = write.Task("t", "A ticket.")


def review(broken: tuple[int, ...]) -> str:
    return json.dumps({"verdicts": [{"preference": p, "verdict": "broken" if p in broken else "kept", "evidence": "e"} for p in range(1, 9)], "ruling": "Do it."})


def fake(prompt: str) -> write.first.Reply:
    return write.first.Reply(review((2, 3)) if prompt.startswith("You are the maintainer") else "code", 0.01, ("m",))


class Write(unittest.TestCase):
    def test_one_answer_and_counts(self) -> None:
        line = write.one_answer(T, 1, 2, "standard", fake)
        self.assertEqual(line["calls"], 3)
        c = write.counts([line])
        self.assertEqual((c["broken_both"], c["broken_either"], c["same_verdict"], c["other_both"]), (1, 1, 1, 1))

    def test_review_needs_all_eight(self) -> None:
        self.assertIsNone(write.parse_review('{"verdicts": [], "ruling": ""}'))
        self.assertIsNotNone(write.parse_review(review(())))

    def test_writer_sees_only_the_task(self) -> None:
        self.assertEqual(write.writer_prompt(T), f"A ticket.\n\n{write.ASK}")

    def test_the_tasks_and_the_key(self) -> None:
        tasks, targets, _ = write.load(write.HERE)
        self.assertEqual(sorted(targets), sorted(t.id for t in tasks))
        self.assertEqual(sorted(targets.values()), sorted([*range(1, 9)] * 2))
        for t in tasks:
            self.assertTrue(80 <= len(t.brief.split()) <= 140, t.id)

    def test_the_checked_ids_are_fixed(self) -> None:
        ids = [f"{i}" for i in range(48)]
        self.assertEqual(write.checked_ids(ids), write.checked_ids(ids[::-1]))
        self.assertEqual(len(write.checked_ids(ids)), 12)


if __name__ == "__main__":
    unittest.main()
