"""Gap classify-2-7: a class directly in the module that asks for nothing does not end the reading of what asks.

README.md, Behavior: the module is checked where "a wave_group marker that groups tests by the module, in the module's
pytestmark or on a test function or a class directly in the module, has no_partial_selection=True": any of them, not
only the first class.  For tests/test_whole.py.
"""
import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

INI = "[pytest]\nwaves = main\nwaves_default = main\n"

ASKS = '@pytest.mark.wave_group(by="module", no_partial_selection=True)'

#: The marker of TestOther, the class before the one that asks: what makes it ask for nothing for the module's group.
NOT_ASKING = {
    "no marker": "",
    "by module without the keyword": '@pytest.mark.wave_group(by="module")',
    "the keyword by class": '@pytest.mark.wave_group(by="class", no_partial_selection=True)',
}

#: What asks after TestOther, and the node id of its test.
ASKING = {
    "a class": (f"{ASKS}\nclass TestK:\n    def test_k(self):\n        pass\n", "test_m.py::TestK::test_k"),
    "a function": (f"{ASKS}\ndef test_k():\n    pass\n", "test_m.py::test_k"),
}


@BOTH
@pytest.mark.parametrize("asking", list(ASKING))
@pytest.mark.parametrize("other", list(NOT_ASKING))
def test_module_is_checked_when_what_asks_comes_after_a_class_that_does_not(pytester, run, other, asking):
    source, asks = ASKING[asking]
    pytester.makeini(INI)
    pytester.makepyfile(
        test_m="import pytest\n\n\ndef test_top():\n    pass\n\n\n"
        f"{NOT_ASKING[other]}\nclass TestOther:\n    def test_o(self):\n        pass\n\n\n{source}"
    )

    # The keyword is on what comes last and is left out: the module is checked all the same, and the tests
    # of its group disagree.
    for selection in (["test_m.py::test_top"], ["-k", "test_top"]):
        result = run(*selection)
        assert result.ret == pytest.ExitCode.USAGE_ERROR, (selection, result.ret, result.outcomes)
        assert result.errors == [
            f"ERROR: {asks} and test_m.py::test_top are in one group, 'test_m.py' of wave 'main', "
            "but only the first has no_partial_selection=True: the tests of a group must agree on it"
        ]
        assert result.outcomes == {}
