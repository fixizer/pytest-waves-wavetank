"""BUG in 322bc21 (fails on the unchanged code): a class that fails to collect for the check with an empty message."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


@BOTH
def test_class_that_fails_to_collect_for_the_check_without_a_message_is_a_configuration_error(pytester, run):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makeconftest(
        """
        import pytest


        def pytest_generate_tests(metafunc):
            if metafunc.cls is not None:
                pytest.fail(pytrace=False)
        """
    )
    pytester.makepyfile(
        test_m="""
        import pytest

        pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


        def test_a():
            pass


        class TestC:
            def test_c(self):
                pass
        """
    )

    result = run("test_m.py::test_a")
    assert result.ret == pytest.ExitCode.USAGE_ERROR, result.ret
    assert len(result.errors) == 1 and result.errors[0].startswith("ERROR: test_m.py::TestC: "), result.errors
