# How Python is written here

The maintainer's rule, set on 19 Dec 2026: as close to functional programming and its type system as Python allows. Code written before that date does not follow all of it yet; new code does, and old code is moved over when it is touched.

- **Data is immutable.** A record is a frozen class. A function returns a new value and leaves its input alone.
- **A shape is a class.** Anything read from outside the program (a model's reply, a settings file, a stored record) is checked against a class when it enters, and typed from then on. Use pydantic models, frozen. No dictionaries with string keys passed between functions.
- **"One of these" is a type.** A fixed set of choices is a `Literal` or an `Enum`; "this or that" is a union of classes. Code that handles one handles every case with `match`, and ends with `assert_never` so the type checker finds a missing case.
- **Functions in the middle are pure.** A check takes data and returns a verdict. A renderer takes data and returns text. Neither reads a file, calls a model or touches git.
- **Effects stay at the edge.** Calling a model, reading and writing files, and pushing happen in one thin outer layer that calls the pure functions.
- **A rejection is a value.** A check returns "accepted" or "rejected, with the reason". An exception means the code is broken. The first goes back to the model; the second becomes a failing test.
- **Types are checked.** Every function has type hints, and `mypy --strict` (set in `pyproject.toml`) runs first in `python3 tools/test_tools.py`.
- **Related things are together.** A package holds everything that serves one thing, an operation or a step inside it. `ops/core` holds only what two or more operations use; code used by one operation or step lives in its package.
- **Inside a package, every module is one kind**, named by the first word of its docstring: `Shapes` (only class definitions of data), `Pure` (functions from values to values), `Effects` (the only modules that read or write files, call a model, run a process, or read the clock or the environment).
- A Shapes or Pure module imports no `subprocess`, `os`, `sys`, `pathlib`, `shutil`, `tempfile`, `datetime` or `time`, no Effects module, and calls no `open`, `print`, `.read_text` or `.write_text`; `random` only as `random.Random(seed)`.
- `test_every_module_is_one_kind` in `tools/test_tools.py` checks this for `ops/`, `tools/push.py` and `hooks/pre-push`. A module that mixes kinds is split, not excused.
- **Say it once (DRY).** Every fact, rule and shape has one home, and everything else is derived from it or points to it. For a shape, the class is the only statement. The schema text shown to a model, and the example with it, are generated from the class. No second schema in another language beside it.
- **Build only what is needed now (YAGNI).** Add a format, an export or an option when something in this repository needs it, and not before. A restructure ends with fewer lines than it started with, or says what forced more.
- **Take the simplest thing that works (KISS).** Fewer parts, fewer names, fewer files. When two designs do the job, the one a newcomer can read in a minute wins. A clever construct needs a reason written beside it.
- **Before you design something, name the standard way.** Say in one line how the language or the field usually does this (a package, a protocol, a hook, a library), and use it unless you can say why not. An agent's first design is whatever is quickest to write next to the code already there; the first design of the operations was folders of loose files loaded by path, written by an agent that could describe the standard way as soon as it was asked.
