#!/usr/bin/env python3
"""Own-tasks with the forecast given before the tasks are written. Everything else is ../own-tasks/run.py."""
import importlib.util, pathlib
here = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("own_tasks", here.parent / "own-tasks" / "run.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.main(root=here, namer_prompt=m.NAMER_COUNT_FIRST)
