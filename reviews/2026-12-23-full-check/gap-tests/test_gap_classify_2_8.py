"""Gap classify-2-8: what asks in a class asks whatever its wave, as in a module.

docs/design/pytest-waves-concept.md section 8.2: the tests that are not selected are looked at "in the module or the
class of a selected test where a group of that test's kind, formed by module or by class, asks to be selected only
whole, whatever its wave".  For tests/test_whole.py, beside test_trigger_does_not_look_at_the_wave, which has a module
only.
"""
import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: The wave of test_2, which asks, and that of test_3, which does not, and the test whose wave is not declared.
WAVES = {
    "what asks is in another wave": ("cleanup", "cleanpu", "test_3"),
    "what asks is in an undeclared wave": ("cleanpu", "cleanup", "test_2"),
}


@BOTH
@pytest.mark.parametrize("case", list(WAVES))
def test_trigger_in_a_class_does_not_look_at_the_wave(pytester, run, case):
    of_asking, of_other, undeclared = WAVES[case]
    pytester.makeini("[pytest]\nwaves = main cleanup\nwaves_default = main\n")
    pytester.makepyfile(
        test_m=f"""
            import pytest


            class TestK:
                @pytest.mark.wave_group(by="class")
                def test_1(self):
                    pass

                @pytest.mark.wave("{of_asking}")
                @pytest.mark.wave_group(by="class", no_partial_selection=True)
                def test_2(self):
                    pass

                @pytest.mark.wave("{of_other}")
                def test_3(self):
                    pass
        """
    )

    # Only test_1, in main, is selected, and only test_2, in another wave, asks: the class is checked all the
    # same, and the undeclared wave of a test that is not selected ends the run.
    for selection in (["test_m.py::TestK::test_1"], ["-k", "test_1"]):
        result = run(*selection)
        assert result.ret == pytest.ExitCode.USAGE_ERROR, (selection, result.ret, result.outcomes)
        assert result.errors == [
            f"ERROR: test_m.py::TestK::{undeclared}: wave 'cleanpu' is not declared in the waves setting"
        ]
        assert result.outcomes == {}
