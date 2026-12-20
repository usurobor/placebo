# How Python is written here

The maintainer's rule, set on 19 Dec 2026: as close to functional programming and its type system as Python allows. Code written before that date does not follow all of it yet; new code does, and old code is moved over when it is touched.

- **Data is immutable.** A record is a frozen class. A function returns a new value and leaves its input alone.
- **A shape is a class.** Anything read from outside the program (a model's reply, a settings file, a stored record) is checked against a class when it enters, and typed from then on. Use pydantic models, frozen. No dictionaries with string keys passed between functions.
- **"One of these" is a type.** A fixed set of choices is a `Literal` or an `Enum`; "this or that" is a union of classes. Code that handles one handles every case with `match`, and ends with `assert_never` so the type checker finds a missing case.
- **Functions in the middle are pure.** A check takes data and returns a verdict. A renderer takes data and returns text. Neither reads a file, calls a model or touches git.
- **Effects stay at the edge.** Calling a model, reading and writing files, and pushing happen in one thin outer layer that calls the pure functions.
- **A rejection is a value.** A check returns "accepted" or "rejected, with the reason". An exception means the code is broken. The first goes back to the model; the second becomes a failing test.
- **Types are checked.** Every function has type hints, and `mypy --strict` (set in `pyproject.toml`) runs first in `python3 tools/test_tools.py`.
- **Related things are together.** A package holds everything that serves one thing. `core/` holds only what operations call; `infra/` holds only wrappers of outside tools; `legacy/` holds what the trial and eng operations still share, and is emptied as each is rewritten.
- **Inside a package, every module is one kind**, named by the first word of its docstring: `Shapes` (only class definitions of data), `Pure` (functions from values to values), `Effects` (the only modules that read or write files, call a model, run a process, or read the clock or the environment).
- In `infra/` and `core/` a module holds its own shapes and functions together, named for what it wraps or does, and its first docstring word names the kind of its main part (`Effects`, `Pure`). The one-kind-per-module rule keeps applying to `ops/`, `kernel/` and `legacy/`.
- A Shapes or Pure module imports no `subprocess`, `os`, `sys`, `pathlib`, `shutil`, `tempfile`, `datetime` or `time`, no Effects module, and calls no `open`, `print`, `.read_text` or `.write_text`; `random` only as `random.Random(seed)`.
- `test_every_module_is_one_kind` in `tools/test_tools.py` checks this for `ops/`, `kernel/`, `legacy/`, `core/`, `infra/` and `tools/push.py`. A module that mixes kinds is split, not excused.
- **Say it once (DRY).** Every fact, rule and shape has one home, and everything else is derived from it or points to it. For a shape, the class is the only statement. The schema text shown to a model, and the example with it, are generated from the class. No second schema in another language beside it.
- **Build only what is needed now (YAGNI).** Add a format, an export or an option when something in this repository needs it, and not before. A restructure ends with fewer lines than it started with, or says what forced more.
- **Take the simplest thing that works (KISS).** Fewer parts, fewer names, fewer files. When two designs do the job, the one a newcomer can read in a minute wins. A clever construct needs a reason written beside it.
- **A function is named for what it does,** so that a reader shown only the call says correctly what happens. One name, one thing: a function that does two things is two functions, or a condition written at the call. On 20 December a function that only commits was called `publish` and one that commits a record and pushes was called `end`; a reader shown the calls took the first to push and the second to touch nothing. The judge: whenever `__all__` of a `core` module changes, a fresh model reads the calls with no code and says what each does, and a call it misreads is renamed.
- **A core module offers what its callers need in `__all__`; everything else starts with an underscore.** A name that only another `core` module uses keeps its name and stays out of `__all__`. The judge: `tests/test_layers.py` fails when an operation or the kernel takes a name from `core` that is not listed.
- **Before you design something, name the standard way.** Say in one line how the language or the field usually does this (a package, a protocol, a hook, a library), and use it unless you can say why not. An agent's first design is whatever is quickest to write next to the code already there; the first design of the operations was folders of loose files loaded by path, written by an agent that could describe the standard way as soon as it was asked.

## How work is done

Agreed on 20 Dec 2026, after three days in which the code grew fivefold and one finding came of it. The principles of the design itself, and of how a layer earns trust, are in [ARCHITECTURE.md](ARCHITECTURE.md).

- **One coherent change at a time.** A commit does one thing, and its message says which. The review at the end of each block of work judges this.
- **A failing test comes first for new behaviour and for a bug fix.** A restructuring is proven another way: the tests are green before it and green after it, unchanged.
- **Small changes.** A commit that adds more than 40 lines of code outside tests states its reason in its message. Moved files count as nothing added. The number is a first guess, to be adjusted. No hook holds it yet; the review at the end of each block reads the list.
- **Name the best current art before designing.** This applies to the design of the whole as much as to one function. On 20 December three new constructs were proposed in an hour where a standard pattern already did the job. The review at the end of each block judges this.
- **Every abstraction must earn its existence** by the complexity it removes from those who use it. Its own code and upkeep are part of its cost. A construct called `Step` was hardened for two days before anyone asked what it removed; the answer was nothing a function call did not.
- **Smallest whole first.** The audit, then the trial, then eng. Nothing new is built on a layer until the layer below has earned trust.
- **Import a service as a module and call through it:** `from core import llm`, then `llm.generate(...)`. A test replaces a function on its module, and a name imported by itself escapes the replacement. [`tests/test_layers.py`](tests/test_layers.py) holds this for operations on `core`.
- **Mock only at a boundary you own.** An operation is tested with a stand-in `core`, and `core` with a stand-in `infra`. `infra` is tested against the real tool. A test asserts the outcome first and the calls second.
