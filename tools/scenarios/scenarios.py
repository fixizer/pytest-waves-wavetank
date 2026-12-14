"""Scenarios for the trial implementation of stage 8 with the recommended options.

Each run gives the expected exit code and texts, derived from the rules before running.
Usage: python scenarios.py [name-substring ...]

To check another implementation: SCEN_SRC=<its src directory> SCEN_CODES_ONLY=1 python scenarios.py
(the src directory must hold pytest_waves and its egg-info, or the package must be installed).
"""
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent.parent
PY = os.environ.get("SCEN_PY", str(SP / "review/.venv/bin/python"))
EXTRA_PATH = os.environ.get("SCEN_EXTRA_PATH", "")
SRC = Path(os.environ.get("SCEN_SRC", HERE / "src"))
#: With SCEN_CODES_ONLY=1 only the exit codes are compared (the texts below are those of the trial in src/).
CODES_ONLY = bool(os.environ.get("SCEN_CODES_ONLY"))
INI = "[pytest]\nwaves = main\nwaves_default = main\n"
MARK = 'pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)'
PARTIAL = "which allows no partial selection"
AGREE = "but only the first has no_partial_selection=True"
PLACE = "goes in the module's pytestmark"
KIND = "goes with a group by module or by class"
FORM = "wave_group marker must have the form"
FAILED = "failed to collect"

M = f"""
import pytest

{MARK}


def test_a():
    pass


def test_b():
    pass


class TestC:
    def test_c(self):
        pass
"""

CHECKS = """
import pytest


class CheckFile(pytest.File):
    def collect(self):
        yield CheckItem.from_parent(self, name="check")


class CheckItem(pytest.Item):
    def runtest(self):
        pass

    def reportinfo(self):
        return self.path, None, "check"


def pytest_collect_file(file_path, parent):
    if file_path.name.startswith("test_") and file_path.suffix == ".py":
        return CheckFile.from_parent(parent, path=file_path)
"""

DESCRIBE = '''
import types
import pytest


class DescribeLike(pytest.Module):
    """Stands in for pytest-describe's DescribeBlock: a pytest.Module that a hook returns inside a module."""

    @classmethod
    def from_parent(cls, parent, obj):
        name = obj.__name__
        self = super().from_parent(parent=parent, path=parent.path, nodeid=parent.nodeid + "::" + name)
        self.name = name
        self.funcobj = obj
        return self

    def _getobj(self):
        module = types.ModuleType(self.funcobj.__name__)
        module.__dict__.update(self.funcobj())
        self.own_markers = list(getattr(self.funcobj, "pytestmark", []))
        return module

    def funcnamefilter(self, name):
        return not name.startswith("_")

    def classnamefilter(self, name):
        return False


def pytest_pycollect_makeitem(collector, name, obj):
    if isinstance(obj, types.FunctionType) and obj.__name__.startswith("describe_"):
        return DescribeLike.from_parent(collector, obj)
'''

G = f"""
import pytest

{MARK}


def test_a():
    pass


def test_b():
    pass


class TestC:
    def test_c(self):
        pass
"""


def r(args, seq, par="same", cache=False, cmd=None, env=None):
    return dict(args=args, seq=seq, par=par, cache=cache, cmd=cmd, env=env or {})


S = []


def scenario(name, files, runs, ini=INI, pre=(), check=None, py=None):
    S.append(dict(name=name, files=files, runs=runs, ini=ini, pre=pre, check=check, py=py))


# ------------------------------------------------------------------ basics
scenario("01 module group", {"test_m.py": M, "test_other.py": "def test_o():\n    pass\n"}, [
    r(["test_m.py"], (0, ["3 passed"])),
    r(["test_m.py::test_a"], (4, [PARTIAL, "test_m.py::test_b, test_m.py::TestC::test_c: left out", "pytest test_m.py"])),
    r(["-k", "test_a"], (4, [PARTIAL, "test_m.py::test_b, test_m.py::TestC::test_c"])),
    r(["test_m.py::test_a", "test_m.py::test_b", "test_m.py::TestC"], (0, ["3 passed"])),
    r(["test_other.py"], (0, ["1 passed"])),
    r(["-k", "test_o"], (0, ["1 passed, 3 deselected"])),
    r(["--deselect", "test_m.py::test_b", "test_m.py"], (4, [PARTIAL, "test_m.py::test_b: left out"])),
    r(["--waves-plan"], (0, ["  group test_m.py (no partial selection)"]), par=None),
    r(["--waves-plan", "-k", "test_a"], (4, [PARTIAL]), par=None),
    r(["--collect-only", "-k", "test_a"], (4, [PARTIAL]), par=None),
    r(["--no-waves", "-k", "test_a"], (0, ["1 passed, 3 deselected"])),
])
scenario("02 class group, keyword on the class", {"test_m.py": """
import pytest


def test_f1():
    pass


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestF:
    def test_1(self):
        pass

    def test_2(self):
        pass
"""}, [
    r(["test_m.py::TestF::test_1"], (4, [PARTIAL, "test_m.py::TestF::test_2: left out of the group 'test_m.py::TestF'", "pytest test_m.py::TestF"])),
    r(["test_m.py::TestF"], (0, ["2 passed"])),
    r(["test_m.py::test_f1"], (0, ["1 passed"])),
    r([], (0, ["3 passed"])),
])
scenario("03 class group, keyword on its methods; a method that disagrees", {"test_m.py": """
import pytest


class TestF:
    @pytest.mark.wave_group(by="class", no_partial_selection=True)
    def test_1(self):
        pass

    @pytest.mark.wave_group(by="class", no_partial_selection=True)
    def test_2(self):
        pass


class TestG:
    @pytest.mark.wave_group(by="class", no_partial_selection=True)
    def test_1(self):
        pass

    @pytest.mark.wave_group(by="class")
    def test_2(self):
        pass


class TestH:
    @pytest.mark.wave_group(by="class", no_partial_selection=True)
    def test_1(self):
        pass

    def test_2(self):
        pass
"""}, [
    r(["test_m.py::TestF::test_1"], (4, [PARTIAL, "test_m.py::TestF::test_2: left out"])),
    r(["test_m.py::TestF"], (0, ["2 passed"])),
    r(["test_m.py::TestG::test_2"], (4, [AGREE, "test_m.py::TestG::test_1 and test_m.py::TestG::test_2"])),
    # TestH::test_2 has no marker: it is in the module's group, and the class group of test_1 is left out whole.
    r(["test_m.py::TestH::test_2"], (0, ["1 passed"])),
    r(["test_m.py::TestH::test_1"], (0, ["1 passed"])),
])
scenario("04 by=class in the pytestmark", {"test_m.py": """
import pytest

pytestmark = pytest.mark.wave_group(by="class", no_partial_selection=True)


def test_f1():
    pass


def test_f2():
    pass


class TestA:
    def test_1(self):
        pass

    def test_2(self):
        pass


class TestInit:
    def __init__(self):
        pass

    def test_i(self):
        pass
"""}, [
    r(["test_m.py::TestA::test_1"], (4, [PARTIAL, "test_m.py::TestA::test_2: left out of the group 'test_m.py::TestA'"])),
    # (ii) checks only the class: the class with __init__ that the node id leaves out is not collected.
    r(["-W", "error::pytest.PytestCollectionWarning", "test_m.py::TestA"], (0, ["2 passed"])),
    r(["test_m.py::test_f1"], (4, [PARTIAL, "test_m.py::test_f2: left out of the group 'test_m.py'"])),
    r(["test_m.py::test_f1", "test_m.py::test_f2"], (0, ["2 passed"])),
])
# ------------------------------------------------------------------ selections
scenario("05 --lf", {"test_m.py": f"""
import pytest

{MARK}


def test_a():
    assert False


def test_b():
    pass
"""}, [
    r(["--lf"], (4, [PARTIAL, "test_m.py::test_b: left out"]), cache=True),
    r(["--lf", "test_m.py"], (4, [PARTIAL, "test_m.py::test_b: left out"]), cache=True),
    r(["--lf", "."], (4, [PARTIAL, "test_m.py::test_b: left out"]), cache=True),
], pre=[["test_m.py"]])
scenario("06 --sw", {"test_m.py": f"""
import pytest

{MARK}


def test_a():
    pass


def test_b():
    assert False


def test_c():
    pass
"""}, [
    r(["--sw"], (4, [PARTIAL, "test_m.py::test_a: left out"]), cache=True),
], pre=[["--sw"]])
scenario("07 doctests of the module are members", {"test_m.py": f'''
import pytest

{MARK}


def helper():
    """
    >>> helper()
    1
    """
    return 1


def test_1():
    pass


def test_2():
    pass
'''}, [
    r(["--doctest-modules", "test_m.py"], (0, ["3 passed"])),
    r(["--doctest-modules", "test_m.py::test_1"], (4, [PARTIAL, "test_m.py::test_m.helper", "test_m.py::test_2"])),
    r(["--doctest-modules", "test_m.py::test_1", "test_m.py::test_2"], (4, [PARTIAL, "test_m.py::test_m.helper: left out"])),
    r(["test_m.py::test_1", "test_m.py::test_2"], (0, ["2 passed"])),
])
scenario("08 the check of a plugin's pytest.File is no member", {"test_m.py": M, "conftest.py": CHECKS}, [
    r(["-k", "not check"], (0, ["3 passed, 1 deselected"])),
    r(["-k", "check"], (0, ["1 passed, 3 deselected"])),
    r([], (0, ["4 passed"])),
])
scenario("09 the keyword on a file group, from a hook", {"test_m.py": "def test_a():\n    pass\n", "conftest.py": CHECKS + """

def pytest_collection_modifyitems(items):
    for item in items:
        if isinstance(item, CheckItem):
            item.add_marker(pytest.mark.wave_group(by="module", no_partial_selection=__import__("os").environ["VALUE"] == "True"))
"""}, [
    r([], (4, [KIND, "the group of a file"]), env={"VALUE": "True"}),
    r([], (4, [KIND, "the group of a file"]), env={"VALUE": "False"}),
])
# ------------------------------------------------------------------ errors of the keyword
for value in ("True", "False"):
    scenario(f"10 forms and places, {value}", {
        "test_name.py": f'import pytest\n\n\n@pytest.mark.wave_group("db", no_partial_selection={value})\ndef test_1():\n    pass\n',
        "test_function.py": f'import pytest\n\n\n@pytest.mark.wave_group(by="function", no_partial_selection={value})\ndef test_1():\n    pass\n',
        "test_alone.py": f"import pytest\n\n\n@pytest.mark.wave_group(no_partial_selection={value})\ndef test_1():\n    pass\n",
        "test_method.py": f'import pytest\n\n\nclass TestC:\n    @pytest.mark.wave_group(by="module", no_partial_selection={value})\n    def test_c(self):\n        pass\n',
        "test_nested.py": f'import pytest\n\n\nclass TestOuter:\n    @pytest.mark.wave_group(by="module", no_partial_selection={value})\n    class TestInner:\n        def test_i(self):\n            pass\n',
    }, [
        r(["test_name.py"], (4, [KIND, "a named group"])),
        r(["test_function.py"], (4, [KIND, 'a group by="function"'])),
        r(["test_alone.py"], (4, [FORM])),
        r(["test_method.py"], (4, [PLACE, "not on test_method.py::TestC::test_c"])),
        r(["test_nested.py"], (4, [PLACE, "not on test_nested.py::TestOuter::TestInner"])),
    ])
scenario("11 values and accepted places", {
    "test_yes.py": 'import pytest\n\n\n@pytest.mark.wave_group(by="module", no_partial_selection="yes")\ndef test_1():\n    pass\n',
    "test_one.py": 'import pytest\n\n\n@pytest.mark.wave_group(by="module", no_partial_selection=1)\ndef test_1():\n    pass\n',
    "test_nested.py": """
import pytest


class TestOuter:
    @pytest.mark.wave_group(by="class", no_partial_selection=True)
    class TestInner:
        def test_1(self):
            pass

        def test_2(self):
            pass
""",
    "test_cls.py": """
import pytest


def test_top():
    pass


@pytest.mark.wave_group(by="module", no_partial_selection=True)
class TestK:
    def test_k(self):
        pass

    class TestInner:
        def test_i(self):
            pass
""",
    "test_fn.py": """
import pytest


def test_1():
    pass


@pytest.mark.wave_group(by="module", no_partial_selection=True)
def test_2():
    pass
""",
}, [
    r(["test_yes.py"], (4, [FORM])),
    r(["test_one.py"], (4, [FORM])),
    r(["test_nested.py"], (0, ["2 passed"])),
    r(["test_nested.py::TestOuter::TestInner::test_1"], (4, [PARTIAL, "TestInner::test_2: left out"])),
    # The keyword on a class at module level: its tests ask, test_top does not: they disagree.
    r(["test_cls.py"], (4, [AGREE])),
    # The marker on a class that the node id leaves out is read without collecting: decision 2's error.
    r(["test_cls.py::test_top"], (4, [AGREE, "test_cls.py::test_top"])),
    r(["test_fn.py::test_1"], (4, [AGREE, "test_fn.py::test_2 and test_fn.py::test_1"])),
    r(["test_fn.py"], (4, [AGREE])),
])
scenario("12 a step overrides the pytestmark without the keyword (decision 2)", {"test_m.py": f"""
import pytest

{MARK}


def test_1():
    pass


@pytest.mark.wave_group(by="module")
def test_2():
    pass
"""}, [
    r(["test_m.py"], (4, [AGREE])),
    r(["test_m.py::test_2"], (4, [AGREE])),
    r(["-k", "test_2"], (4, [AGREE])),
])
# ------------------------------------------------------------------ decisions 13 and 14
scenario("13 a written False asks for nothing (decision 14)", {"test_m.py": """
import pytest

pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=False)


def test_a():
    pass


@pytest.mark.wave("mian")
def test_b():
    pass


class TestInit:
    def __init__(self):
        pass

    def test_i(self):
        pass
"""}, [
    r(["-W", "error::pytest.PytestCollectionWarning", "test_m.py::test_a"], (0, ["1 passed"])),
    r(["-k", "test_a"], (0, ["1 passed, 1 deselected"])),
])
scenario("14 a class group that asks does not have its module checked (decision 14)", {"test_m.py": """
import pytest


def test_x():
    pass


@pytest.mark.wave("mian")
def test_y():
    pass


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestFlow:
    def test_1(self):
        pass


class TestInit:
    def __init__(self):
        pass

    def test_i(self):
        pass
"""}, [
    r(["-W", "error::pytest.PytestCollectionWarning", "test_m.py::test_x"], (0, ["1 passed"])),
    r(["-k", "test_x"], (0, ["1 passed, 2 deselected"])),
])
scenario("15 the trigger does not look at the wave (decision 14)", {"test_m.py": """
import pytest


def test_a():
    pass


@pytest.mark.wave("cleanup")
@pytest.mark.wave_group(by="module", no_partial_selection=True)
def test_z():
    pass


@pytest.mark.wave("nosuch")
def test_y():
    pass
""", "test_n.py": """
import pytest


def test_a():
    pass


@pytest.mark.wave("nosuch")
def test_y():
    pass
"""}, [
    r(["-k", "test_a", "test_m.py"], (4, ["test_m.py::test_y: wave 'nosuch' is not declared"])),
    r(["-k", "test_a", "test_n.py"], (0, ["1 passed, 1 deselected"])),
], ini="[pytest]\nwaves = main cleanup\nwaves_default = main\n")
scenario("16 stop_on_failure of tests that are not selected (decision 13, recommended D)", {"test_m.py": f"""
import pytest

{MARK}


def test_a():
    pass


@pytest.mark.wave("other")
@pytest.mark.wave_group(by="module", no_partial_selection=True, stop_on_failure=True)
def test_x():
    pass


@pytest.mark.wave("other")
def test_y():
    pass
""", "test_fn.py": f"""
import pytest

{MARK}


def test_a():
    pass


@pytest.mark.wave("other")
@pytest.mark.wave_group(by="function", stop_on_failure=True)
def test_f():
    pass
""", "test_val.py": f"""
import pytest

{MARK}


def test_a():
    pass


@pytest.mark.wave("other")
@pytest.mark.wave_group(by="module", no_partial_selection=True, stop_on_failure="yes")
def test_v():
    pass
""", "test_plain.py": """
import pytest


def test_a():
    pass


@pytest.mark.wave("other")
@pytest.mark.wave_group(by="function", stop_on_failure=True)
def test_f():
    pass
"""}, [
    # The agreement on stop_on_failure counts the selected tests only.
    r(["-k", "test_a", "test_m.py"], (0, ["1 passed, 2 deselected"])),
    r(["test_m.py"], (4, ["but only the first has stop_on_failure=True"])),
    # A test's own errors of stop_on_failure count where it is classified.
    r(["-k", "test_a", "test_fn.py"], (4, ["test_fn.py::test_f", "does not stop at its first failure"])),
    r(["-k", "test_a", "test_val.py"], (4, ["test_val.py::test_v", FORM])),
    r(["-k", "test_a", "test_plain.py"], (0, ["1 passed, 1 deselected"])),
], ini="[pytest]\nwaves = main other\nwaves_default = main\n")
# ------------------------------------------------------------------ collection for the check
scenario("17 a class collected for the check: warning, failure (decisions 4 and 11)", {"test_m.py": f"""
import pytest

{MARK}


def test_a():
    pass


class TestInit:
    def __init__(self):
        pass

    def test_i(self):
        pass
""", "test_p.py": f"""
import pytest

{MARK}


def test_a():
    pass


class TestP:
    @pytest.mark.parametrize("x", [1])
    def test_p(self):
        pass
"""}, [
    r(["test_m.py::test_a"], (0, ["1 passed, 1 warning"])),
    r(["-W", "error::pytest.PytestCollectionWarning", "test_m.py::test_a"], (4, ["test_m.py::TestInit: collected to find", FAILED])),
    r(["test_m.py"], (0, ["1 passed, 1 warning"])),
    r(["--keep-duplicates", "test_m.py::test_a", "test_m.py"], (0, ["2 passed, 1 warning"])),
    r(["test_p.py::test_a"], (4, ["test_p.py::TestP: collected to find", FAILED])),
])
scenario("18 a class whose collection is skipped is no error", {"test_sk.py": f"""
import pytest

{MARK}


def test_a():
    pass


class TestBackend:
    def test_b(self):
        pass
""", "conftest.py": """
import pytest


def pytest_generate_tests(metafunc):
    if metafunc.cls is not None and metafunc.cls.__name__ == "TestBackend":
        pytest.skip("no backend here")
"""}, [
    r(["test_sk.py"], (0, ["1 passed, 1 skipped"])),
    r(["test_sk.py::test_a"], (0, ["1 passed"])),
])


def check_starts(project, mode):
    lines = (project / "starts.log").read_text().split("\n") if (project / "starts.log").exists() else []
    counts = {}
    for line in filter(None, lines):
        counts[line] = counts.get(line, 0) + 1
    (project / "starts.log").unlink(missing_ok=True)
    doubled = {key: n for key, n in counts.items() if n != 1}
    classes = sorted({key.split(" ", 1)[1] for key in counts})
    ok = not doubled and classes == ["test_m.py::TestA", "test_m.py::TestB"]
    return ok, f"collectstart per process: {counts}"


scenario("19 a class that pytest collected is not collected again", {"test_m.py": f"""
import pytest

{MARK}


class TestA:
    def test_1(self):
        pass

    def test_2(self):
        pass


class TestB:
    def test_3(self):
        pass
""", "conftest.py": """
import os

import pytest


@pytest.hookimpl(wrapper=True)
def pytest_collectstart(collector):
    if isinstance(collector, pytest.Class):
        with open(os.path.join(os.path.dirname(__file__), "starts.log"), "a") as log:
            log.write(f"{os.environ.get('PYTEST_XDIST_WORKER', 'seq')} {collector.nodeid}\\n")
    return (yield)
"""}, [
    r(["test_m.py::TestA::test_1"], (4, [PARTIAL, "test_m.py::TestA::test_2, test_m.py::TestB::test_3: left out"])),
], check=check_starts)
scenario("20 nested classes are members", {"test_m.py": f"""
import pytest

{MARK}


class TestOuter:
    class TestDeep:
        def test_d(self):
            pass


class TestC:
    def test_c(self):
        pass

    class TestInner:
        def test_i(self):
            pass
"""}, [
    r(["test_m.py::TestC::test_c", "test_m.py::TestC::TestInner"], (4, [PARTIAL, "test_m.py::TestOuter::TestDeep::test_d: left out"])),
    r(["test_m.py::TestC::test_c", "test_m.py::TestOuter"], (4, [PARTIAL, "test_m.py::TestC::TestInner::test_i: left out"])),
    r(["test_m.py::TestC", "test_m.py::TestOuter"], (0, ["3 passed"])),
])
scenario("21 unittest and parametrized tests are members", {"test_u.py": f"""
import unittest

import pytest

{MARK}


def test_a():
    pass


class TestU(unittest.TestCase):
    def test_u(self):
        pass
""", "test_p.py": f"""
import pytest

{MARK}


@pytest.mark.parametrize("x", [1, 2])
def test_p(x):
    pass
"""}, [
    r(["test_u.py::test_a"], (4, [PARTIAL, "test_u.py::TestU::test_u: left out"])),
    r(["test_u.py"], (0, ["2 passed"])),
    r(["test_p.py::test_p[1]"], (4, [PARTIAL, "test_p.py::test_p[2]: left out"])),
    r(["-k", "test_p"], (0, ["2 passed"])),
])
scenario("22 the group is its wave, its kind and its key", {"test_m.py": f"""
import pytest

{MARK}


def test_a():
    pass


def test_b():
    pass


@pytest.mark.wave("other")
def test_x():
    pass


@pytest.mark.wave("other")
def test_y():
    pass


@pytest.mark.wave_group("test_m.py")
def test_named():
    pass
"""}, [
    # All of the module group of wave main, none of that of wave other, and not the named group.
    r(["-k", "test_a or test_b"], (0, ["2 passed, 3 deselected"])),
    r(["-k", "test_a or test_x or test_y"], (4, [PARTIAL, "test_m.py::test_b: left out of the group 'test_m.py' of wave 'main'"])),
    r(["-k", "test_named"], (0, ["1 passed, 4 deselected"])),
], ini="[pytest]\nwaves = main other\nwaves_default = main\n")
# ------------------------------------------------------------------ decision 15
BAD = "import nonexistent_module_xyz\n"
GI = G.replace("class TestC:", "class TestInit:\n    def __init__(self):\n        pass\n\n    def test_i(self):\n        pass\n\n\nclass TestC:")
CTRLC = """
FIRED = []


def pytest_collectstart(collector):
    if collector.name == "TestC" and not FIRED:
        FIRED.append(1)
        raise KeyboardInterrupt
"""
scenario("23 a collection that pytest stops (decision 15)", {"test_bad.py": BAD, "test_g.py": G}, [
    r(["-x", "test_bad.py", "test_g.py::test_a"], (2, ["1 error during collection"], [PARTIAL]), par=(2, ["stopping after 1 failures"], [PARTIAL])),
    r(["-x", "test_g.py::test_a", "test_bad.py"], (2, ["1 error during collection"], [PARTIAL]), par=(2, ["stopping after 1 failures"], [PARTIAL])),
    r(["--collect-only", "-x", "test_bad.py", "test_g.py::test_a"], (2, ["1 error during collection"], [PARTIAL]), par=None),
    # Without -x the collection is whole, and the configuration error keeps its priority.
    r(["test_bad.py", "test_g.py::test_a"], (4, [PARTIAL])),
])
scenario("24 -x stops in the middle of the module (decision 15)", {"test_g.py": GI}, [
    r(["-x", "-W", "error::pytest.PytestCollectionWarning", "test_g.py"], (1, ["stopping after 1 failures"], [PARTIAL]), par=(2, ["stopping after"], [PARTIAL])),
])
scenario("25 Ctrl-C during collection (decision 15)", {"test_g.py": G, "conftest.py": CTRLC}, [
    r(["test_g.py"], (2, ["KeyboardInterrupt"], [PARTIAL]), par=(2, ["keyboard-interrupt"], [PARTIAL])),
])
scenario("26 hooks around pytest_collection_modifyitems (decision 15)", {"test_g.py": G, "raise_after.py": """
import pytest


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_collection_modifyitems():
    yield
    raise RuntimeError("a plugin's wrapper fails after its yield")
""", "swallow.py": """
import pytest


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_collection_modifyitems():
    try:
        return (yield)
    except RuntimeError:
        return None
""", "raiser.py": """
def pytest_collection_modifyitems(items):
    raise RuntimeError("an implementation inside the wrappers fails")
""", "main_in_except.py": """
import sys

import pytest

try:
    raise ValueError("handled by an outer frame")
except ValueError:
    code = pytest.main(sys.argv[1:])
sys.exit(code)
"""}, [
    r(["-p", "raise_after", "test_g.py::test_a"], (3, ["RuntimeError: a plugin's wrapper fails after its yield"], [PARTIAL]), par=None),
    r(["-p", "swallow", "-p", "raiser", "test_g.py::test_a"], (4, [PARTIAL]), par=None),
    r(["test_g.py::test_a"], (4, [PARTIAL]), par=None, cmd="main_in_except.py"),
])
scenario("27 another configuration error keeps its priority in a stopped collection", {"test_g.py": """
import pytest

pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


@pytest.mark.wave("mian")
def test_typo():
    pass


class TestInit:
    def __init__(self):
        pass

    def test_i(self):
        pass


class TestC:
    def test_c(self):
        pass
"""}, [
    r(["-x", "-W", "error::pytest.PytestCollectionWarning", "test_g.py"], (4, ["test_g.py::test_typo: wave 'mian' is not declared"], [PARTIAL]), par=None),
])
# ------------------------------------------------------------------ recommended B, C, E and the limits
scenario("28 a plugin's collector inside the module (recommended B)", {"conftest.py": DESCRIBE, "test_d.py": f"""
import pytest

{MARK}


def test_top():
    pass


def describe_block():
    def it_works():
        pass

    def it_still_works():
        pass

    return locals()
""", "test_d2.py": """
import pytest


@pytest.mark.wave_group(by="module", no_partial_selection=True)
def describe_block():
    def it_works():
        pass

    def it_still_works():
        pass

    return locals()
""", "test_d3.py": """
import pytest


def describe_block():
    @pytest.mark.wave_group(by="module", no_partial_selection=True)
    def it_works():
        pass

    return locals()
"""}, [
    r(["test_d.py"], (0, ["3 passed"])),
    r(["test_d.py::test_top"], (4, [PARTIAL, "test_d.py::describe_block::it_works, test_d.py::describe_block::it_still_works: left out"])),
    r(["-k", "it_works", "test_d.py"], (4, [PARTIAL, "test_d.py::test_top, test_d.py::describe_block::it_still_works: left out"])),
    r(["test_d2.py"], (4, [PLACE, "not on test_d2.py::describe_block"])),
    r(["-k", "it_works", "test_d2.py"], (4, [PLACE])),
    r(["test_d3.py"], (4, [PLACE, "not on test_d3.py::describe_block::it_works"])),
])
scenario("29 a test that a hook adds after collection (recommended C: a limit)", {"test_added.py": f"""
import pytest

{MARK}


def test_x():
    pass


def test_y():
    pass
""", "conftest.py": """
import pytest


def _added():
    pass


def pytest_collection_modifyitems(session, items):
    module = next(item.parent for item in items if item.name == "test_x")
    items.append(pytest.Function.from_parent(module, name="test_added_by_hook", callobj=_added))
"""}, [
    r(["-k", "not test_added_by_hook"], (0, ["2 passed, 1 deselected"])),
    r(["-k", "test_added_by_hook"], (4, [PARTIAL, "test_added.py::test_x, test_added.py::test_y: left out"])),
    r([], (0, ["3 passed"])),
])
scenario("30 both keywords (recommended E)", {"test_m.py": """
import pytest

pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True, no_partial_selection=True)


def test_1():
    assert False


def test_2():
    pass
"""}, [
    r(["test_m.py"], (1, ["1 failed, 1 skipped"])),
    r(["--waves-plan"], (0, ["  group test_m.py (stop on failure, no partial selection)"]), par=None),
    r(["test_m.py::test_2"], (4, [PARTIAL, "test_m.py::test_1: left out"])),
])
scenario("31 markers that a hook adds (decision 12: a limit)", {"test_m.py": "def test_a():\n    pass\n\n\ndef test_b():\n    pass\n", "conftest.py": """
import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        item.add_marker(pytest.mark.wave_group(by="module", no_partial_selection=True))
"""}, [
    r(["test_m.py::test_a"], (4, [AGREE])),
    r(["-k", "test_a"], (4, [PARTIAL, "test_m.py::test_b: left out"])),
    r(["test_m.py"], (0, ["2 passed"])),
])
scenario("32 a partial selection that one worker alone finds", {"test_m.py": f"""
import os

import pytest

{MARK}


def test_a():
    pass


if os.environ.get("PYTEST_XDIST_WORKER") == "gw0":

    def test_only_gw0():
        pass
"""}, [
    r(["-k", "test_a"], (0, ["1 passed"]), par=(4, [PARTIAL, "test_m.py::test_only_gw0: left out"])),
])

MAIN = bool(os.environ.get("SCEN_PYTEST_MAIN"))
scenario("33 a class and its base class both have a marker (recommended A: pytest decides)", {"test_m.py": """
import pytest


class Base:
    pytestmark = pytest.mark.wave_group(by="class")


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class TestStrict(Base):
    def test_s1(self):
        pass

    def test_s2(self):
        pass


@pytest.mark.wave_group(by="class", no_partial_selection=True)
class BaseAsks:
    pass


@pytest.mark.wave_group(by="class")
class TestLoose(BaseAsks):
    def test_l1(self):
        pass

    def test_l2(self):
        pass
""", "test_w.py": """
import pytest


@pytest.mark.wave("other")
class Base:
    pass


@pytest.mark.wave("main")
class TestD(Base):
    def test_1(self):
        pass
""", "test_t.py": """
import pytest


@pytest.mark.wave_group(by="module", no_partial_selection=True)
class Base:
    pass


def test_top():
    pass


class TestK(Base):
    def test_k(self):
        pass
"""}, [
    # Up to pytest 9.2 the marker of the base class is the closest one; pytest's development version reverses it.
    r(["test_m.py::TestStrict::test_s1"], (4, [PARTIAL, "TestStrict::test_s2: left out"]) if MAIN else (0, ["1 passed"])),
    r(["test_m.py::TestLoose::test_l1"], (0, ["1 passed"]) if MAIN else (4, [PARTIAL, "TestLoose::test_l2: left out"])),
    r(["--waves-plan", "test_w.py"], (0, ["wave main\n  group test_w.py\n    test_w.py::TestD::test_1"] if MAIN else ["wave other\n  group test_w.py\n    test_w.py::TestD::test_1"]), par=None),
    # A marker that a class at module level inherits is read from its node without collecting it, in either version.
    r(["test_t.py::test_top"], (4, [AGREE, "test_t.py::TestK::test_k and test_t.py::test_top"])),
], ini="[pytest]\nwaves = main other\nwaves_default = main\n")

if __name__ == "__main__":
    wanted = sys.argv[1:]
    root = HERE / "run"
    bad = 0
    total = 0
    for s in S:
        if wanted and not any(w in s["name"] for w in wanted):
            continue
        project = root / s["name"].split(" ", 1)[0]
        shutil.rmtree(project, ignore_errors=True)
        project.mkdir(parents=True)
        (project / "pytest.ini").write_text(s["ini"])
        for name, text in s["files"].items():
            (project / name).write_text(textwrap.dedent(text).lstrip("\n"))
        print(f"== {s['name']}")
        for mode in ("seq", "par"):
            for run in s["runs"]:
                expected = run["seq"] if mode == "seq" or run["par"] == "same" else run["par"]
                if expected is None:
                    continue
                shutil.rmtree(project / ".pytest_cache", ignore_errors=True)
                env = dict(os.environ, PYTHONPATH=os.pathsep.join(filter(None, [str(SRC), str(project), EXTRA_PATH])), PYTHONDONTWRITEBYTECODE="1", **run["env"])
                env.pop("PYTEST_ADDOPTS", None)
                base = [PY, run["cmd"]] if run["cmd"] else [PY, "-m", "pytest"]
                common = ["-q"] + ([] if run["cache"] else ["-p", "no:cacheprovider"]) + (["-n", "2"] if mode == "par" else [])
                for pre in s["pre"]:
                    subprocess.run([PY, "-m", "pytest", "-q", *(["-n", "2"] if mode == "par" else []), *pre], cwd=project, env=env, capture_output=True, text=True, timeout=120)
                done = subprocess.run([*base, *common, *run["args"]], cwd=project, env=env, capture_output=True, text=True, timeout=180)
                out = done.stdout + done.stderr
                code, texts, *rest = expected
                if mode == "par":
                    # pytest-xdist's summary leaves out the deselected count, and each worker gives its own warnings.
                    texts = [t.split(",")[0] if (" deselected" in t or " warning" in t) and " passed" in t else t for t in texts]
                absent = rest[0] if rest else []
                if CODES_ONLY:
                    texts, absent = [], []
                problems = []
                if done.returncode != code:
                    problems.append(f"exit {done.returncode}, expected {code}")
                problems += [f"missing: {t!r}" for t in texts if t not in out]
                problems += [f"unexpected: {t!r}" for t in absent if t in out]
                if code == 4 and out.count("ERROR: ") != 1 and "ERROR: " in out:
                    problems.append(f"the error is printed {out.count('ERROR: ')} times")
                if s["check"] is not None:
                    ok, note = s["check"](project, mode)
                    if not ok:
                        problems.append(note)
                total += 1
                label = " ".join(run["args"]) or "(no arguments)"
                if run["cmd"]:
                    label = f"{run['cmd']} {label}"
                if run["env"]:
                    label += f" {run['env']}"
                print(f"  [{mode}] {'ok  ' if not problems else 'DIFF'} {code} | {label}" + ("" if not problems else "\n         " + "; ".join(problems) + "\n         " + " | ".join(line for line in out.splitlines() if line.startswith(("ERROR", "INTERNALERROR> R", "!!!")) or " passed" in line or " failed" in line or " error" in line)[:600]))
                bad += bool(problems)
    print(f"\n{total} runs, {bad} differ from what the rules give")
