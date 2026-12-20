"""The layers may use only what lies below them (ARCHITECTURE.md, "Five layers"), read from every tracked file's imports."""
import ast
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]

# The operations that still import `legacy`. This tuple may only shrink: an operation leaves it when it no longer imports legacy, never joins it.
STILL_ON_LEGACY = ("trial", "eng")

# The files of kernel/ that still name an operation (whole word). This tuple may only shrink: the kernel must know no operation by name.
KERNEL_STILL_NAMES = ("kernel/commit/read.py", "kernel/commit/rules.py", "kernel/push/pure.py")

THIRD_PARTY = ("pydantic", "jinja2", "yaml")      # the libraries that only `base` imports, of the layers; see test_no_layer_but_base_imports_a_third_party_library
OURS = ("base", "infra", "core", "kernel", "ops", "legacy", "tools", "trials", "tests")

SERVICES = ("llm", "execution", "files")     # core's service modules: called through the module, `from core import llm`


def tracked(*suffixes: str) -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    return [p for p in out if p.endswith(suffixes) and (ROOT / p).exists()]


def imports(path: str) -> list[tuple[str, str]]:
    """(dotted module, the import as written) for every absolute import in a file; `from a import b` yields `a` and `a.b`."""
    return imports_in(ast.parse((ROOT / path).read_text(), filename=path))


def imports_in(tree: ast.AST) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out += [(a.name, f"import {a.name}") for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            written = f"from {node.module} import {', '.join(a.name for a in node.names)}"
            out += [(node.module, written)] + [(f"{node.module}.{a.name}", written) for a in node.names]
    return out


def uses(path: str, *packages: str) -> list[str]:
    return [written for module, written in imports(path) if module.split(".")[0] in packages]


def op_of(path: str) -> str | None:
    parts = path.split("/")
    return parts[1] if parts[0] == "ops" and len(parts) > 2 else None


def broken(path: str) -> list[str]:
    top, op = path.split("/")[0], op_of(path)
    found = []
    if top == "base":
        found += [(w, "base imports nothing of ours: it holds a library and knows nothing above it") for m, w in imports(path) if m.split(".")[0] in OURS and m.split(".")[0] != "base"]
    if top == "infra":
        found += [(w, "infra imports nothing of ours above it") for w in uses(path, "ops", "core", "kernel", "legacy")]
    if top == "kernel":
        found += [(w, "the kernel imports no legacy: legacy is the trial's and eng's, and the kernel judges them from outside") for w in uses(path, "legacy")]
    if top == "core":
        found += [(w, "core imports only infra and base") for w in uses(path, "ops", "kernel", "legacy")]
    if op:
        found += [(w, f"ops/{op} imports only core") for w in uses(path, "kernel", "infra", "base")]
        found += [(w, f"ops/{op} imports no other operation") for m, w in imports(path) if m.startswith("ops.") and m.split(".")[1] != op]
        if op not in STILL_ON_LEGACY:
            found += [(w, f"ops/{op} imports legacy only while it is in STILL_ON_LEGACY") for w in uses(path, "legacy")]
            found += [(w, f"ops/{op} calls core's services through the module: `from core import llm`") for m, w in imports(path)
                      if any(m == f"core.{s}" for s in SERVICES) and w.startswith(f"from core.{m.split('.')[1]} import")]
    if top not in ("kernel", "tests", "tools"):
        found += [(w, "only kernel, tests and tools import kernel") for w in uses(path, "kernel")]
    return [f"{path}: {w}  ({why})" for w, why in found]


def test_no_file_imports_a_layer_it_may_not_use() -> None:
    violations = sorted({v for p in tracked(".py") for v in broken(p)})
    assert not violations, "layer rules broken:\n" + "\n".join(violations)


def test_still_on_legacy_names_only_operations_that_still_import_legacy() -> None:
    for name in STILL_ON_LEGACY:
        files = [p for p in tracked(".py") if op_of(p) == name]
        assert files, f"STILL_ON_LEGACY names {name!r}, which is not an operation under ops/"
        assert any(uses(p, "legacy") for p in files), f"ops/{name} no longer imports legacy: remove {name!r} from STILL_ON_LEGACY"


def operations() -> list[str]:
    return sorted({p.split("/")[1] for p in tracked("__init__.py") if p.startswith("ops/") and p.count("/") == 2})


def names_an_operation(path: str) -> list[str]:
    text = (ROOT / path).read_text()
    return [op for op in operations() if re.search(rf"\b{re.escape(op)}\b", text)]


def test_the_kernel_names_no_operation() -> None:
    ops = operations()
    assert ops, "no operation found under ops/"
    named = {p for p in tracked(".py", ".md", "MARKER", "commit-msg", "pre-push") if p.startswith("kernel/") and names_an_operation(p)}
    new = sorted(named - set(KERNEL_STILL_NAMES))
    assert not new, "the kernel names an operation: " + "; ".join(f"{p}: {names_an_operation(p)}" for p in new)


def test_kernel_still_names_lists_only_files_that_still_name_an_operation() -> None:
    gone = [p for p in KERNEL_STILL_NAMES if not (ROOT / p).exists() or not names_an_operation(p)]
    assert not gone, f"no longer naming an operation: remove from KERNEL_STILL_NAMES: {gone}"


def outside_core(*roots: str) -> list[str]:
    """The tracked Python files that are neither core's own nor a test: the users of core."""
    return [p for p in tracked(".py") if not p.startswith(("core/", "tests/")) and (not roots or p.split("/")[0] in roots or p in roots)]


def facades() -> list[str]:
    """The public modules of core: every module of core/ whose name does not start with an underscore."""
    return sorted(p.removeprefix("core/").removesuffix(".py") for p in tracked(".py") if p.startswith("core/") and p != "core/__init__.py" and not p.split("/")[1].startswith("_"))


def taken_from_core(path: str) -> set[tuple[str, str]]:
    """(core module, name) for every name a file takes from a core module: `from core.x import y`, and `x.y` where `x` came in by `from core import x`."""
    tree = ast.parse((ROOT / path).read_text(), filename=path)
    taken: set[tuple[str, str]] = set()
    modules: dict[str, str] = {}      # the name a core module is known by here -> the module
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == "core":
            modules.update({a.asname or a.name: a.name for a in node.names})
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module and node.module.startswith("core."):
            taken |= {(node.module.split(".")[1], a.name) for a in node.names}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in modules:
            taken.add((modules[node.value.id], node.attr))
    return taken


def test_nothing_outside_core_and_tests_imports_a_private_module_of_core() -> None:
    found = [f"{p}: {w}" for p in outside_core() for m, w in imports(p) if m.startswith("core._")]
    assert not found, "a core module whose name starts with an underscore is core's own:\n" + "\n".join(sorted(set(found)))


def test_what_code_outside_core_takes_from_core_is_in_the_all_of_a_facade() -> None:
    import importlib
    found = [(p, m, n) for p in outside_core() for m, n in sorted(taken_from_core(p))]
    assert found, "no use of core found outside core/ and tests/"
    outside = [f"{p}: core.{m}.{n} is not in the __all__ of core/{m}.py" for p, m, n in found if m not in facades() or n not in importlib.import_module(f"core.{m}").__all__]
    assert not outside, "\n".join(outside)


def test_every_name_in_the_all_of_a_facade_has_a_user_outside_core_and_tests() -> None:
    import importlib
    used = {taken for p in outside_core() for taken in taken_from_core(p)}
    unused = [f"core.{m}: {n}" for m in facades() for n in importlib.import_module(f"core.{m}").__all__ if (m, n) not in used]
    assert not unused, "a facade exposes a name only with a user outside core and tests:\n" + "\n".join(unused)


def test_every_name_in_the_all_of_a_facade_exists() -> None:
    import importlib
    missing = [f"core.{m}: {n}" for m in facades() for n in importlib.import_module(f"core.{m}").__all__ if not hasattr(importlib.import_module(f"core.{m}"), n)]
    assert not missing, missing


def test_every_facade_only_re_exports() -> None:
    """A facade is imports and one `__all__`, and nothing else: no function, no class, no value of its own."""
    for m in facades():
        body = ast.parse((ROOT / f"core/{m}.py").read_text()).body
        other = [type(n).__name__ for n in body if not (isinstance(n, (ast.ImportFrom, ast.Assign)) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
        assert not other, f"core/{m}.py holds more than imports and __all__: {other}"


# The files that sit on top of core and must not reach below it.
ABOVE_INFRA = ("kernel/cli.py", "kernel/github.py", "kernel/launch.py", "kernel/load.py")


def test_the_audit_and_the_kernel_run_files_import_no_infra() -> None:
    files = [p for p in tracked(".py") if p.startswith("ops/audit/") or p in ABOVE_INFRA]
    assert set(ABOVE_INFRA) <= set(files)
    found = sorted(f"{p}: {w}" for p in files for w in uses(p, "infra", "base"))
    assert not found, "these reach below core:\n" + "\n".join(found)


# ---- base wraps the libraries that have no effects, and only base imports them ----------------------------------------------------------------------------------

# Named exceptions, which are not moved in this task and import a library directly: `legacy/`, `ops/trial`, `ops/eng`, `tools/` and `trials/`.
# Everything else that is code of a layer (`infra/`, `core/`, `kernel/`) gets shapes and rendering from `base`.
LAYERS_WITHOUT_LIBRARIES = ("infra/", "core/", "kernel/")
# What base may not reach: it has no effects of its own (no files, no processes, no network, no clock, no chance).
NO_EFFECTS_IN_BASE = ("os", "sys", "pathlib", "subprocess", "shutil", "tempfile", "io", "socket", "urllib", "http", "time", "datetime", "random", "importlib")


def base_modules() -> list[str]:
    return [p for p in tracked(".py") if p.startswith("base/") and p != "base/__init__.py"]      # `__init__.py` is empty: the package, not a module that wraps


def test_no_layer_but_base_imports_a_third_party_library() -> None:
    found = sorted(f"{p}: {w}" for p in tracked(".py") if p.startswith(LAYERS_WITHOUT_LIBRARIES) for w in uses(p, *THIRD_PARTY))
    assert not found, "a library is imported by base alone; take it from base:\n" + "\n".join(found)


def test_base_imports_the_standard_library_and_libraries_only_and_none_that_has_effects() -> None:
    import sys
    allowed = set(sys.stdlib_module_names) | set(THIRD_PARTY)
    found = []
    for p in base_modules():
        for module, written in imports(p):
            top = module.split(".")[0]
            if top in NO_EFFECTS_IN_BASE:
                found.append(f"{p}: {written}  (base has no effects: no files, processes, network or clock)")
            elif top not in allowed and top != "base":
                found.append(f"{p}: {written}  (base imports the standard library and the library it wraps, nothing else)")
    assert not found, "\n".join(found)


def test_every_module_of_base_imports_a_third_party_library() -> None:
    assert base_modules(), "no module found under base/"
    bare = [p for p in base_modules() if not uses(p, *THIRD_PARTY)]
    assert not bare, f"base wraps a third-party library; a module that imports none does not belong here, put it in the layer that uses it: {bare}"


# ---- the judge of an operation on core: it has no input or output of its own -----------------------------------------------------------------------------------------

REFUSED_FOR_AN_OPERATION = {
    "os": "the environment and the files", "sys": "the process", "pathlib": "the files", "subprocess": "other programs", "shutil": "the files", "io": "streams",
    "importlib": "the files its own package holds (a file it needs is a tracked file, read from `this.files`)", "socket": "the network", "urllib": "the network", "http": "the network",
    "base": "the layer two below core (ask `core`)", "time": "the clock (the run carries when it started)", "random": "chance", "infra": "the tools below core (ask `core`)", "legacy": "the old machinery", "kernel": "the layer above"}
ALLOWED_FOR_AN_OPERATION = frozenset({"__future__", "typing", "datetime", "zoneinfo", "re", "json", "dataclasses", "enum", "math", "textwrap", "itertools", "functools", "pydantic", "posixpath"})
# `datetime` and `zoneinfo` for the types and for formatting a time the run carries; `posixpath` is string work on a path in a repository, with no access to a file.
CLOCK_CALLS = frozenset({"now", "today", "utcnow"})


def judged_as_an_operation(path: str, tree: ast.AST, own: str) -> list[str]:
    """Why a module of the operation `own` (its package, `ops.audit`) may not stand as it is: an import beyond core and pure helpers, a call of `open`, a read of the clock."""
    found = []
    for module, written in imports_in(tree):
        top = module.split(".")[0]
        if top in REFUSED_FOR_AN_OPERATION:
            found.append(f"{path}: {written}: an operation is given {REFUSED_FOR_AN_OPERATION[top]} by core; it has no `{top}` of its own")
        elif top == "core":
            if module != "core" and module.split(".")[1] not in facades():
                found.append(f"{path}: {written}: an operation takes only the facades of core")
        elif not (module == own or module.startswith(own + ".") or top in ALLOWED_FOR_AN_OPERATION or module == "collections.abc" or module.startswith("collections.abc.")):
            found.append(f"{path}: {written}: is not on the list of what an operation may import")
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
            found.append(f"{path}: line {node.lineno}: a call of `open`: an operation reads and writes files only through core")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in CLOCK_CALLS:
            found.append(f"{path}: line {node.lineno}: a read of the clock (`.{node.func.attr}()`): the run carries when it started")
    return found


def test_an_operation_on_core_has_no_input_or_output_of_its_own() -> None:
    on_core = [op for op in operations() if op not in STILL_ON_LEGACY]
    assert on_core, "no operation on core found"
    found = []
    for p in tracked(".py"):
        if (op := op_of(p)) in on_core:
            found += judged_as_an_operation(p, ast.parse((ROOT / p).read_text(), filename=p), f"ops.{op}")
    assert not found, "an operation on core works through core alone:\n" + "\n".join(found)


def test_the_judge_of_an_operation_refuses_what_it_names() -> None:
    def judge(source: str) -> list[str]:
        return judged_as_an_operation("ops/x/run.py", ast.parse(source), "ops.x")
    for source, why in (("import os", "`os`"), ("from pathlib import Path", "`pathlib`"), ("import subprocess", "`subprocess`"), ("from importlib import resources", "`importlib`"),
                        ("import time", "`time`"), ("from infra import git", "`infra`"), ("from legacy import step", "`legacy`"), ("from kernel import cli", "`kernel`"),
                        ("import yaml", "not on the list"), ("import jinja2", "not on the list"), ("from jinja2 import Template", "not on the list"), ("from core import _execution", "only the facades"), ("from core._llm import generate", "only the facades"),
                        ("open('f')", "`open`"), ("from datetime import datetime\ndatetime.now()", "clock"), ("from datetime import date\ndate.today()", "clock")):
        assert any(why in f for f in judge(source)), (source, judge(source))
    allowed = "from __future__ import annotations\nimport re\nfrom collections.abc import Mapping\nfrom core import llm\nfrom core.shape import Shape\nfrom ops.x import other\nfrom datetime import datetime\n"
    assert judge(allowed) == []
    assert judge("import ops.x.findings\nimport collections.abc") == []
    assert judge("import collections") != []


# ---- in an operation on core, only a module that says "Effects:" has effects through core --------------------------------------------------------------------------

EFFECTFUL_IN_CORE = frozenset({("llm", "generate"), ("files", "write")})      # the calls of core that reach outside: a model, and a file of the repository. Every other name core gives an operation is pure.


def effects_in_a_pure_module(path: str, tree: ast.Module) -> list[str]:
    """The calls and imports of an effectful function of core in a module whose docstring does not start "Effects:"."""
    if (ast.get_docstring(tree) or "").startswith("Effects:"):
        return []
    modules = {(a.asname or a.name): a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.level == 0 and n.module == "core" for a in n.names}
    calls = [f"{path}: line {n.lineno}: `{n.value.id}.{n.attr}` is effectful and this module is not `Effects:`" for n in ast.walk(tree)
             if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and (modules.get(n.value.id), n.attr) in EFFECTFUL_IN_CORE]
    imports = [f"{path}: line {n.lineno}: imports `{a.name}` of core.{n.module[5:]}, which is effectful and this module is not `Effects:`" for n in ast.walk(tree)
               if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("core.") for a in n.names if (n.module[5:], a.name) in EFFECTFUL_IN_CORE]
    return calls + imports


def test_in_an_operation_on_core_only_an_effects_module_calls_an_effectful_function_of_core() -> None:
    found = []
    for p in tracked(".py"):
        if op_of(p) and op_of(p) not in STILL_ON_LEGACY:
            found += effects_in_a_pure_module(p, ast.parse((ROOT / p).read_text(), filename=p))
    assert not found, "a module of an operation that is not `Effects:` is pure:\n" + "\n".join(found)


def test_the_judge_of_effects_refuses_a_call_or_import_in_a_pure_module_and_allows_one_in_an_effects_module() -> None:
    body = "from core import llm\ndef f(this):\n    return llm.generate('p', check=lambda a: llm.generate('q'))\n"
    assert effects_in_a_pure_module("ops/x/ask.py", ast.parse('"""Effects: asks."""\n' + body)) == []
    assert len(effects_in_a_pure_module("ops/x/findings.py", ast.parse('"""Pure: judges."""\n' + body))) == 2
    assert len(effects_in_a_pure_module("ops/x/run.py", ast.parse(body))) == 2      # no docstring: not an Effects module
    assert len(effects_in_a_pure_module("ops/x/findings.py", ast.parse('"""Pure: judges."""\nfrom core.llm import generate\n'))) == 1
    assert effects_in_a_pure_module("ops/x/findings.py", ast.parse('"""Pure: judges."""\nfrom core import llm\ndef f():\n    return llm.describe(1)\n')) == []
    writes = "from core import files\ndef f():\n    files.write('a', 'b')\n"
    assert effects_in_a_pure_module("ops/x/report.py", ast.parse('"""Effects: writes."""\n' + writes)) == []
    assert len(effects_in_a_pure_module("ops/x/report.py", ast.parse('"""Pure: renders."""\n' + writes))) == 1


def _is_a_call(node: ast.AST | None) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, (ast.Name, ast.Attribute))


def _is_a_result(node: ast.AST | None, result: str) -> bool:
    """`execution.<result>(...)`."""
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == result
            and isinstance(node.func.value, ast.Name) and node.func.value.id == "execution")


def _without_docstring(body: list[ast.stmt]) -> list[ast.stmt]:
    return body[1:] if isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) else body


def _only_renames(f: ast.FunctionDef) -> bool:
    """The step is one call of another function with the very arguments it was given: the same idea under two names."""
    body = _without_docstring(f.body)
    call = body[0].value if len(body) == 1 and isinstance(body[0], (ast.Return, ast.Expr)) else None
    return isinstance(call, ast.Call) and not call.keywords and [getattr(a, "id", None) for a in call.args] == [a.arg for a in f.args.args]


def only_steps(path: str, tree: ast.Module) -> list[str]:
    """Why the `run.py` of an operation is not a composed method: `run` is not the first function, something other than functions follows imports, a function after `run` is not a step that `run` calls (in call order, of one to four lines, and not a mere rename of one call),
    or the body of `run` is more than assignments from one call, bare calls, and a last line that returns `execution.Succeeded(...)`: no `if`, a step that meets a fault raises."""
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    others = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom)) and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
    if others or not functions or functions[0].name != "run":
        return [f"{path}: run.py is imports, then the function `run`, then its steps: no constants, classes or other statements, and `run` first"]
    run_, steps = functions[0], functions[1:]
    names = {f.name for f in steps}
    body = _without_docstring(run_.body)
    problems = []
    called = [n.func.id for n in ast.walk(run_) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in names]
    if list(dict.fromkeys(called)) != [f.name for f in steps]:
        problems.append(f"{path}: the functions after `run` are the steps `run` calls, in the order it first calls them: {[f.name for f in steps]} against {list(dict.fromkeys(called))}")
    for f in steps:
        inner = _without_docstring(f.body)
        if (inner[-1].end_lineno or 0) - inner[0].lineno + 1 > 4:
            problems.append(f"{path}: the step `{f.name}` is more than four lines: it delegates to a module below")
        if _only_renames(f):
            problems.append(f"{path}: the step `{f.name}` only calls another function with its own arguments: give that function this name and call it from `run`")
    steps_only = (isinstance(body[-1], ast.Return) and _is_a_result(body[-1].value, "Succeeded")
                  and all(isinstance(n, (ast.Assign, ast.Expr)) and _is_a_call(n.value) for n in body[:-1])
                  and not any(isinstance(n, ast.If) for n in ast.walk(run_)))
    if not steps_only:
        problems.append(f"{path}: `run` must be assignments from one call, bare calls, and a last line that returns `execution.Succeeded(...)`, with no `if`: a step that meets a fault raises")
    return problems


def test_the_run_of_every_operation_on_core_is_only_its_steps() -> None:
    found = []
    for p in tracked(".py"):
        if p.endswith("/run.py") and op_of(p) and op_of(p) not in STILL_ON_LEGACY:
            found += only_steps(p, ast.parse((ROOT / p).read_text(), filename=p))
    assert not found, "an operation's `run` is its steps and nothing else:\n" + "\n".join(found)


GOOD_STEPS = ("import x\n\ndef run(this):\n    a = one(this)\n    b = x.mid(a)\n    two(a)\n    return execution.Succeeded(message=x.three(b))\n\n"
              "def one(this):\n    return x.one(this.a)\n\ndef two(a):\n    x.two(a, 1)\n")


def test_the_judge_of_steps_refuses_work_inline_a_constant_a_stray_function_a_step_that_is_long_an_if_and_a_mere_rename() -> None:
    assert only_steps("ops/x/run.py", ast.parse(GOOD_STEPS)) == []
    for source in ("X = 1\n" + GOOD_STEPS,      # a constant
                   GOOD_STEPS + "def other():\n    pass\n",      # a function `run` does not call
                   GOOD_STEPS.replace("def run", "def first():\n    pass\n\ndef run"),      # `run` is not first
                   GOOD_STEPS.replace("b = x.mid(a)", "b = x.mid(a) + 1"),      # work inline
                   GOOD_STEPS.replace("a = one(this)", "a = this.x"),      # not a step
                   GOOD_STEPS.replace("return execution.Succeeded(message=x.three(b))", "return x.three(b)"),      # no explicit Succeeded
                   GOOD_STEPS.replace("    two(a)\n", "    two(a)\n    if a:\n        raise ValueError(a)\n"),      # an `if`
                   GOOD_STEPS.replace("x.two(a, 1)", "x.two(a, 1)\n    x.two(a, 1)\n    x.two(a, 1)\n    x.two(a, 1)\n    x.two(a, 1)"),      # a step of five lines
                   GOOD_STEPS.replace("x.two(a, 1)", "x.two(a)"),      # a step that only renames
                   GOOD_STEPS.replace("    two(a)\n    return", "    return")):      # a step that run never calls
        assert only_steps("ops/x/run.py", ast.parse(source)) != [], source


# ---- the one list of core's public names ----------------------------------------------------------------------------------------------------------------------------

def listed_names() -> tuple[dict[str, tuple[str, str]], list[str], str]:
    """From the section "What `core` gives" of ARCHITECTURE.md: the rows `| `module.name` | who | why |` as {module.name: (who, why)}, the names listed twice, and the section's text."""
    text = (ROOT / "ARCHITECTURE.md").read_text()
    section = text[text.index("### What `core` gives"):text.index("### How an operation is asked")]
    rows = re.findall(r"^\| `(\w+\.\w+)` \|([^|]*)\|(.*)\|\s*$", section, re.M)
    names = [name for name, _, _ in rows]
    return {name: (who.strip(), why.strip()) for name, who, why in rows}, sorted({n for n in names if names.count(n) > 1}), section


def exported_names() -> list[str]:
    import importlib
    return [f"{m}.{n}" for m in facades() for n in importlib.import_module(f"core.{m}").__all__]


def test_the_list_in_architecture_is_the_all_of_the_facades_with_a_reason_for_each_name() -> None:
    listed, twice, section = listed_names()
    exported = exported_names()
    assert not twice, f"listed more than once in ARCHITECTURE.md: {twice}"
    assert not sorted(set(exported) - set(listed)), f"exported and not listed in ARCHITECTURE.md, 'What core gives': {sorted(set(exported) - set(listed))}"
    assert not sorted(set(listed) - set(exported)), f"listed in ARCHITECTURE.md and not exported: {sorted(set(listed) - set(exported))}"
    assert not (empty := [n for n, (who, why) in listed.items() if not who or not why]), f"a name with no user or no reason in ARCHITECTURE.md: {empty}"
    stated = re.search(r"`core` has (\d+) public names", section)
    assert stated and int(stated.group(1)) == len(exported), f"ARCHITECTURE.md says {stated and stated.group(1)} public names; core exports {len(exported)}"
    for question in ("What can the caller not do today", "one step of a sequence", "What is removed or merged"):
        assert question in section, f"the three questions of a new name: {question!r} is missing"
