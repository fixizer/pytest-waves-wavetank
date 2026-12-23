"""Gap classify-2-6: a test that another plugin puts directly in a class is one of the tests of its group by class.

README.md, Behavior: where a class is checked, "all tests directly in the class, count as well, for the errors of
their own markers and the agreement on no_partial_selection".  A test that a plugin returns from
pytest_pycollect_makeitem for a class is directly in that class as a method is, though it is no pytest.Function.
For tests/test_whole.py.
"""
import textwrap

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

INI = "[pytest]\nwaves = main\nwaves_default = main\n"

#: Makes a test that is no pytest.Function of each function whose name starts with "check_", with its markers.
CHECK_IN_CLASS = """
import pytest


class Check(pytest.Item):
    def runtest(self):
        pass


def pytest_pycollect_makeitem(collector, name, obj):
    if name.startswith("check_"):
        item = Check.from_parent(collector, name=name)
        item.own_markers.extend(getattr(obj, "pytestmark", []))
        return item
"""

BY_CLASS = '@pytest.mark.wave_group(by="class")'
ASKS = '@pytest.mark.wave_group(by="class", no_partial_selection=True)'

#: The marker of the class, that of check_2 in it, and the error of a run that selects test_1 only.
CASES = {
    "left out of the selection": (
        ASKS,
        "",
        "ERROR: group 'test_m.py::TestK' of wave 'main' allows no partial selection (no_partial_selection=True), "
        "but the run leaves out test_m.py::TestK::check_2: select the whole group, as with: pytest test_m.py::TestK",
    ),
    "without the keyword": (
        ASKS,
        BY_CLASS,
        "ERROR: test_m.py::TestK::test_1 and test_m.py::TestK::check_2 are in one group, 'test_m.py::TestK' of wave 'main', "
        "but only the first has no_partial_selection=True: the tests of a group must agree on it",
    ),
    "alone with the keyword": (
        BY_CLASS,
        ASKS,
        "ERROR: test_m.py::TestK::check_2 and test_m.py::TestK::test_1 are in one group, 'test_m.py::TestK' of wave 'main', "
        "but only the first has no_partial_selection=True: the tests of a group must agree on it",
    ),
    "with an undeclared wave": (
        ASKS,
        '@pytest.mark.wave("mian")',
        "ERROR: test_m.py::TestK::check_2: wave 'mian' is not declared in the waves setting",
    ),
}


@BOTH
@pytest.mark.parametrize("case", list(CASES))
def test_test_of_another_plugin_directly_in_the_class_is_a_test_of_its_group(pytester, run, case):
    of_class, of_check, error = CASES[case]
    pytester.makeini(INI)
    pytester.makeconftest(CHECK_IN_CLASS)
    methods = f"def test_1(self):\n    pass\n\n{of_check}\ndef check_2(self):\n    pass\n"
    pytester.makepyfile(test_m=f"import pytest\n\n\n{of_class}\nclass TestK:\n" + textwrap.indent(methods, "    "))

    # Each way of leaving check_2 out: by node id, and by -k, which deselects it after its collection.
    for selection in (["test_m.py::TestK::test_1"], ["-k", "test_1"]):
        result = run(*selection)
        assert result.ret == pytest.ExitCode.USAGE_ERROR, (selection, result.ret, result.outcomes)
        assert result.errors == [error]
        assert result.outcomes == {}
    # Selected whole, the group runs, check_2 with it: it is in the group of the class.
    if case == "left out of the selection":
        result = run("test_m.py::TestK")
        assert result.ret == pytest.ExitCode.OK, (result.ret, result.errors)
        assert result.outcomes == {"test_m.py::TestK::test_1": "passed", "test_m.py::TestK::check_2": "passed"}
        assert result.attributes["test_m.py::TestK::check_2", "call"]["group"] == {"kind": "class", "key": "test_m.py::TestK"}
