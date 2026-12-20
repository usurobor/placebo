import pathlib
import sys
from collections.abc import Iterator

import pytest

from core import _execution as execution

PACKAGE = "fakeops"


@pytest.fixture
def fake(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[pathlib.Path]:
    """A temporary `fakeops` package of operations, importable for the length of the test."""
    ops = tmp_path / PACKAGE
    files = {
        "__init__.py": "",
        "good/__init__.py": "", "good/run.py": "from core import execution\nfrom core.commit import Commit\nfrom core.files import FileText\n\ndef run(this):\n    open('seen.txt', 'w').write(this.name + '|' + this.request)\n    return execution.Change(files=(FileText(path='done.txt', text='done\\n'),), message=Commit(type='feat', scope='core', subject='done'))\n",
        "refuses/__init__.py": "", "refuses/run.py": "from core import execution\n\ndef run(this):\n    return execution.Failed(reason='not today')\n",
        "raises/__init__.py": "", "raises/run.py": "def run(this):\n    raise ValueError('it broke')\n",
        "norun/__init__.py": "", "norun/run.py": "x = 1\n",
        "brokenimport/__init__.py": "", "brokenimport/run.py": "import not_a_module_anywhere\n",
        "Capital/__init__.py": "", "Capital/run.py": "def run(this):\n    raise SystemExit\n",
        "norunfile/__init__.py": "", "norunfile/other.py": "",
    }
    for name, text in files.items():
        (ops / name).parent.mkdir(parents=True, exist_ok=True)
        (ops / name).write_text(text)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.chdir(tmp_path)
    yield tmp_path
    for m in [m for m in sys.modules if m == PACKAGE or m.startswith(PACKAGE + ".")]:
        del sys.modules[m]
    execution._current.set(None)
