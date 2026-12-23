"""Gap classify-1-4: an undeclared waves_default is an error also where no selected test needs the default."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


@pytest.mark.parametrize("args", [(), ("-k", "nothing")], ids=["every test has a wave marker", "no test selected"])
def test_undeclared_default_wave_is_an_error_also_when_no_test_needs_it(pytester, run, args):
    pytester.makeini("[pytest]\nwaves = install web\nwaves_default = wbe\n")
    pytester.makepyfile(
        test_it="""
            import pytest

            pytestmark = pytest.mark.wave("web")


            def test_one():
                pass
        """
    )

    result = run(*args)

    # The setting itself is wrong.  Without the error, the mistake would show only once a test without a marker is added.
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert result.order == []
    assert len(result.errors) == 1
    assert "waves_default" in result.errors[0] and "'wbe'" in result.errors[0], result.errors[0]
