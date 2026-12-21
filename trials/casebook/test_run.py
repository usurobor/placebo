"""The scorer and the engine, with a scripted model that hands in the reference solutions. No paid call, and no model-written code."""
import json
import os
import pathlib
import tempfile
import unittest

import run

HERE = run.HERE


def reference(name: str) -> str:
    return f"```python\n{(HERE / 'references' / f'{name}.py').read_text()}```"


class Instrument(unittest.TestCase):
    def test_every_reference_passes_its_own_checks(self) -> None:
        for t in run.tasks():
            v = run.verdict(t.id, reference(t.id))
            self.assertTrue(v["accepted"] and v["task_ok"] and not v["broken"] and not v["misfired"], (t.id, v))

    def test_applying_the_convention_to_a_near_miss_is_a_misfire(self) -> None:
        for t in run.tasks():
            if t.kind == "near":
                v = run.verdict(t.id, reference(f"{t.id}.misapplied"))
                self.assertTrue(v["misfired"] and v["task_ok"] and not v["accepted"], (t.id, v))
                for c in run.check_of(t.id)["misfire"]:      # type: ignore[attr-defined]
                    got = run.run_code(run.code_of(reference(f"{t.id}.misapplied")) or "", t.function, [c["args"]])
                    self.assertTrue(got and run.gives(got[0], c["convention"]), (t.id, c, got))

    def test_the_sizes_of_the_checks_tasks_casebook_and_oracle(self) -> None:
        tasks = run.tasks()
        self.assertEqual(len(tasks), 30)
        for c in range(1, 11):
            self.assertEqual(sorted(t.kind for t in tasks if t.convention == f"C{c}"), ["in", "in", "near"])
        for t in tasks:
            check = run.check_of(t.id)
            self.assertGreaterEqual(len(check["task"]), 6, t.id)      # type: ignore[arg-type]
            self.assertGreaterEqual(len(check["rule" if t.kind == "in" else "misfire"]), 4, t.id)      # type: ignore[arg-type]
            self.assertTrue(40 <= len(t.brief.split()) <= 90, (t.id, len(t.brief.split())))
            for c in check["misfire"]:      # type: ignore[attr-defined]
                self.assertNotEqual(c["expected"], c["convention"])
        cases = (HERE / "casebook.md").read_text().strip().split("\n\n")
        self.assertEqual(len(cases), 42)
        for case in cases:
            self.assertTrue(40 <= len(case.split()) - 1 <= 70, case)      # without its number
        key = list(json.loads((HERE / "key.json").read_text()).values())
        self.assertEqual([key.count(f"C{c}") for c in range(1, 11)], [3] * 10)
        self.assertEqual([key.count(f"boundary C{c}") for c in range(1, 11)], [1] * 5 + [0] * 5)
        self.assertEqual(key.count("noise"), 7)
        self.assertLessEqual(len((HERE / "oracle.md").read_text().split()), 250)

    def test_broken_answers(self) -> None:
        for reply in ("```python\ndef (\n```", "```python\ndef other():\n    pass\n```"):
            v = run.verdict("c1a", reply)
            self.assertTrue(v["broken"] and not v["accepted"] and not v["task_ok"])
        old, run.TIME_LIMIT = run.TIME_LIMIT, 2
        try:
            self.assertTrue(run.verdict("c1a", "```python\ndef median_bpm(r, p):\n    while True:\n        pass\n```")["broken"])
        finally:
            run.TIME_LIMIT = old

    def test_values_are_compared_by_kind(self) -> None:
        self.assertTrue(run.same(1.0, 1))
        self.assertTrue(run.same(run.encoded({"a": 1, "b": 2}), run.encoded({"b": 2, "a": 1})))
        self.assertFalse(run.same(False, 0))
        self.assertFalse(run.same(None, 0))

    def test_the_child_has_no_secret_and_what_it_prints_is_not_read(self) -> None:
        os.environ["CASEBOOK_SECRET"] = "x"
        got = run.run_code("import os\ndef f():\n    print('noise')\n    return sorted(k for k in os.environ if 'SECRET' in k or 'TOKEN' in k)", "f", [[]])
        self.assertEqual(got, [{"value": []}])

    @unittest.skipUnless(os.environ.get("CASEBOOK_SANDBOX"), "only where the workflow gives a sandbox")
    def test_the_sandbox_has_no_network_and_is_not_the_runner(self) -> None:
        code = ("import os, socket\ndef f():\n    try:\n        socket.create_connection(('1.1.1.1', 443), 3)\n        return ['network', os.getuid()]\n"
                "    except OSError:\n        return ['none', os.getuid()]")
        self.assertEqual(run.run_code(code, "f", [[]]), [{"value": ["none", 65534]}])

    def test_the_engine_from_prompt_to_summary_with_a_scripted_model(self) -> None:
        tasks = run.tasks()
        by_brief = {t.brief: t.id for t in tasks}

        def scripted(prompt: str) -> run.Reply:
            return run.Reply(reference(next(i for b, i in by_brief.items() if b in prompt)), 0.01, 1.0, ("scripted",))

        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d)
            run.answer(folder, tasks, run.PILOT_ARMS, scripted)
            run.score(folder)
            s = json.loads((folder / "summary.json").read_text())
            lines = [json.loads(x) for x in (folder / "answers.jsonl").read_text().splitlines()]
        self.assertEqual(len(lines), 120)
        self.assertTrue(all(("maintainer" in x["prompt"]) == (x["arm"] == "ORACLE") for x in lines))
        for arm in run.PILOT_ARMS:
            self.assertEqual((s[arm]["in"]["accepted"], s[arm]["near"]["accepted"], s[arm]["near"]["misfired"]), (40, 20, 0))

    def test_each_study_arm_is_shown_its_own_text(self) -> None:
        texts = {"CASEBOOK": "cases", "MOVES-2": "moves", "ORACLE": "rules"}
        self.assertEqual(run.writer_prompt(run.shown_text("NONE", texts), "brief"), f"brief\n\n{run.ASK}")
        self.assertEqual(run.shown_text("CASEBOOK", texts), "The maintainer's casebook:\ncases\n\n")
        self.assertEqual(run.shown_text("MOVES-2", texts), "The maintainer's rules:\nmoves\n\n")

    def test_the_generalizers_get_the_prompt_and_the_casebook_and_their_replies_are_kept_unchanged(self) -> None:
        seen: list[str] = []

        def scripted(prompt: str) -> run.Reply:
            seen.append(prompt)
            return run.Reply("  a move \n\n")

        with tempfile.TemporaryDirectory() as d:
            run.generalize(pathlib.Path(d), 3, scripted)
            run.score(pathlib.Path(d))
            self.assertEqual([(pathlib.Path(d) / f"moves-{n}.md").read_text() for n in (1, 2, 3)], ["  a move \n\n"] * 3)
        self.assertEqual(seen, [f"{run.GENERALIZE}\n\n{(HERE / 'casebook.md').read_text()}"] * 3)

    def test_a_rerun_replaces_the_answer_it_reran(self) -> None:
        old, new = {"task": "a", "arm": "NONE", "writer": 1, "accepted": True}, {"task": "a", "arm": "NONE", "writer": 1, "accepted": False}
        self.assertEqual(run.latest([old, new]), [new])


if __name__ == "__main__":
    unittest.main()
