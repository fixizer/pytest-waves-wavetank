"""Gap test for classify-2-9: stop_on_failure takes True or False only, so None is an error too.

Would become entries of WRONG_FORM in tests/test_configuration.py.
"""
from __future__ import annotations

import pytest


@pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)
@pytest.mark.parametrize("form", ['"database"', 'by="module"', 'by="class"', 'by="function"'])
def test_stop_on_failure_with_the_value_none(pytester, run, form):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(
        test_it=f"""
            import pytest


            @pytest.mark.wave_group({form}, stop_on_failure=None)
            def test_one():
                pass
        """
    )

    result = run()

    # Only True and False are accepted: None is not read as a keyword that is not given.
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert result.order == []
    assert len(result.errors) == 1
    assert "test_it.py::test_one: " in result.errors[0] and "stop_on_failure=None)" in result.errors[0]
