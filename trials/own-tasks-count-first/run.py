#!/usr/bin/env python3
"""The prime trial with its loop closed: the forecast question exactly as prime asked it, the same six arms, and then,
in a second message of the same conversation, the request to write the 10 tasks. Fresh copies attempt them.
Stages and scoring are ../own-tasks/run.py; question and arms are read from ../prime/trial.yaml."""
import importlib.util, pathlib
import yaml
here = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("own_tasks", here.parent / "own-tasks" / "run.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
prime = yaml.safe_load((here.parent / "prime" / "trial.yaml").read_text())
question = next(t["prompt"] for t in prime["tasks"] if t["id"] == "wrong")
m.main(root=here, two_messages=question, arms=prime["arms"])
