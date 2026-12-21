# How to write an operation

Files (`ops/<name>/`):
- `__init__.py`: constants two or more modules share, each said once; a one-module constant lives in its module.
- `run.py`: the entry `run` and its steps. Other modules: model-asking; shapes and checks of the reply; report data and commit message.
- Shipped text files (prompt, template) sit beside the code, never inlined.

Rules:
- Each module docstring starts `Pure:` or `Effects:`, then what the module holds.
- Effects happen only in `run.py` and the model-asking module; all else is pure and deterministic (time from `this.started`).
- Import only core's public facades (`from core import execution, files, llm, template`; `core.shape`, `core.commit`, `core.trail`), never underscore modules. Sibling imports are absolute: `from ops.<name>.<module> import ...`.
- `run(this: execution.Execution) -> execution.Succeeded` comes first. Its body is assignments piping each result into the next step, then `return execution.Succeeded(message=...)`. Steps are module-level functions below it in call order, each delegating mechanics to other modules.
- Failure: an outside-world failure arrives as a returned value; the receiving step raises `execution.Fault(reason)`. A refusal of a model reply is a returned `str | None` (None = accepted). No try/except.
- Data: `Shape` subclasses (core.shape), typed fields: `Text` for non-empty strings, `str` where empty is legal, tuples not lists, optional as `X | None = None`. A `Protocol` states what is needed of a foreign value. Trailing comments give a field's meaning.
- Constants: module-level UPPER_CASE, trailing comment saying what it is and the path base: repository files from the repository root, shipped files relative to the operation's folder. Read shipped files with `this.own_files[NAME]`, repository files with `this.files` (path → text); write with `files.write(path, text)`.
- Python strips and places text; the template only places and loops, so every value (formatting, counting, escaping, grouping) is decided in Python into a report-data shape.
- A function takes only what it uses, annotated; `this` only where needed. No globals, no mutation.
- Names pass the cold-reader test: `get_x`, `x_of`, `x_shown`, `update_x_file`, predicates `x_is_in_y`. Public functions get a one-line docstring.
