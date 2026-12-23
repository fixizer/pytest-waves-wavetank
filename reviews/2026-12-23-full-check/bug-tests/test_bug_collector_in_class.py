"""Bug found beside classify-2-6: the tests of a collector that another plugin makes inside a class escape the check.

A describe block of pytest-describe 3.2.0 inside a class is a collector directly in the class.  Its tests are in the
group of the class (the plan and report.waves say so), but the check reads only the tests directly in the class, so a
selection of the methods that leaves the block's tests out passes.  README.md: "a group may be selected only whole: a
run that selects some but not all of its tests ... stops with a configuration error".  FAILS on the unchanged code.
"""
import textwrap

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

INI = "[pytest]\nwaves = main\nwaves_default = main\n"

#: As PLAIN_COLLECTOR in tests/test_whole.py: a collector for each function whose name starts with "plain_".
PLAIN_COLLECTOR = """
import pytest


class PlainItem(pytest.Item):
    def runtest(self):
        pass


class Plain(pytest.Collector):
    def collect(self):
        yield PlainItem.from_parent(self, name="inside")


def pytest_pycollect_makeitem(collector, name, obj):
    if name.startswith("plain_"):
        node = Plain.from_parent(collector, name=name)
        node.own_markers.extend(getattr(obj, "pytestmark", []))
        return node
"""

ASKS = '@pytest.mark.wave_group(by="class", no_partial_selection=True)'
KEY = "test_m.py::TestK"

#: What is in the class beside plain_one, the marker of plain_one, and the error.
CASES = {
    "left out": (
        "def test_1(self):\n    pass\n",
        "",
        f"ERROR: group '{KEY}' of wave 'main' allows no partial selection (no_partial_selection=True), "
        f"but the run leaves out {KEY}::plain_one::inside: select the whole group, as with: pytest {KEY}",
    ),
    "disagrees": (
        "def test_1(self):\n    pass\n",
        '@pytest.mark.wave_group(by="class")',
        f"ERROR: {KEY}::test_1 and {KEY}::plain_one::inside are in one group, '{KEY}' of wave 'main', "
        "but only the first has no_partial_selection=True: the tests of a group must agree on it",
    ),
    "undeclared wave": (
        "def test_1(self):\n    pass\n",
        '@pytest.mark.wave("mian")',
        f"ERROR: {KEY}::plain_one::inside: wave 'mian' is not declared in the waves setting",
    ),
}


@BOTH
@pytest.mark.parametrize("selection", [[f"{KEY}::test_1"], ["-k", "test_1"]], ids=["node id", "-k"])
@pytest.mark.parametrize("case", list(CASES))
def test_tests_of_a_collector_inside_the_class_are_tests_of_its_group(pytester, run, case, selection):
    beside, marker, error = CASES[case]
    pytester.makeini(INI)
    pytester.makeconftest(PLAIN_COLLECTOR)
    body = f"{beside}\n{marker}\ndef plain_one():\n    pass\n"
    pytester.makepyfile(test_m=f"import pytest\n\n\n{ASKS}\nclass TestK:\n" + textwrap.indent(body, "    "))

    if case == "left out":
        # The test inside the collector is in the group of the class.
        assert run("--waves-plan").plan == {
            "main": [(f"{KEY} (no partial selection)", [f"{KEY}::test_1", f"{KEY}::plain_one::inside"])]
        }
    result = run(*selection)
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert result.errors == [error]


@BOTH
def test_class_that_holds_only_collectors(pytester, run):
    pytester.makeini(INI)
    pytester.makeconftest(PLAIN_COLLECTOR)
    body = "def plain_one():\n    pass\n\ndef plain_two():\n    pass\n"
    pytester.makepyfile(test_m=f"import pytest\n\n\n{ASKS}\nclass TestK:\n" + textwrap.indent(body, "    "))

    result = run(f"{KEY}::plain_one")
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert f"the run leaves out {KEY}::plain_two::inside" in result.errors[0]
