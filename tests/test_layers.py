"""The layers may use only what lies below them (ARCHITECTURE.md, "Where this is going: four layers"), read from every tracked file's imports."""
import ast
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]

# The operations that still import `legacy`. This tuple may only shrink: an operation leaves it when it no longer imports legacy, never joins it.
STILL_ON_LEGACY = ("trial", "eng")

# The files of kernel/ that still name an operation (whole word). This tuple may only shrink: the kernel must know no operation by name.
KERNEL_STILL_NAMES = ("kernel/commit/read.py", "kernel/commit/rules.py", "kernel/push/pure.py")

SERVICES = ("llm", "repo", "execution")     # core's service modules: called through the module, `from core import llm`


def tracked(*suffixes: str) -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    return [p for p in out if p.endswith(suffixes) and (ROOT / p).exists()]


def imports(path: str) -> list[tuple[str, str]]:
    """(dotted module, the import as written) for every absolute import in a file; `from a import b` yields `a` and `a.b`."""
    out: list[tuple[str, str]] = []
    for node in ast.walk(ast.parse((ROOT / path).read_text(), filename=path)):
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
    if top == "infra":
        found += [(w, "infra imports nothing of ours above it") for w in uses(path, "ops", "core", "kernel", "legacy")]
    if top == "kernel":
        found += [(w, "the kernel imports no legacy: legacy is the trial's and eng's, and the kernel judges them from outside") for w in uses(path, "legacy")]
    if top == "core":
        found += [(w, "core imports only infra") for w in uses(path, "ops", "kernel", "legacy")]
    if op:
        found += [(w, f"ops/{op} imports only core") for w in uses(path, "kernel", "infra")]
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


def test_what_ops_and_kernel_take_from_core_is_in_its_all() -> None:
    import importlib
    found = [(p, m, n) for p in tracked(".py") if p.split("/")[0] in ("ops", "kernel") for m, n in sorted(taken_from_core(p))]
    assert found, "no use of core found under ops/ and kernel/"
    outside = [f"{p}: core.{m}.{n} is not in core/{m}.py's __all__" for p, m, n in found if n not in importlib.import_module(f"core.{m}").__all__]
    assert not outside, "\n".join(outside)


def test_every_name_in_a_core_all_exists() -> None:
    import importlib
    modules = [p.removeprefix("core/").removesuffix(".py") for p in tracked(".py") if p.startswith("core/") and p != "core/__init__.py"]
    missing = [f"core.{m}: {n}" for m in modules for n in importlib.import_module(f"core.{m}").__all__ if not hasattr(importlib.import_module(f"core.{m}"), n)]
    assert not missing, missing
