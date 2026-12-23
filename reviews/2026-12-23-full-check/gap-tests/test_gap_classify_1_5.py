"""Gap classify-1-5: by=None is not a form of wave_group that the README shows."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


@pytest.mark.parametrize("marker", ["wave_group(by=None)", "wave_group(by=None, stop_on_failure=True)"])
def test_group_by_none_is_a_marker_in_a_wrong_form(pytester, run, marker):
    pytester.makeini("[pytest]\nwaves = install web\nwaves_default = web\n")
    pytester.makepyfile(
        test_it=f"""
            import pytest


            @pytest.mark.{marker}
            def test_one():
                pass
        """
    )

    result = run()

    # by= takes "module", "class" or "function".  None is not taken for the default, which is to leave the marker out.
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert result.order == []
    assert len(result.errors) == 1
    assert all(part in result.errors[0] for part in ["test_it.py::test_one", "wave_group marker", marker]), result.errors[0]
