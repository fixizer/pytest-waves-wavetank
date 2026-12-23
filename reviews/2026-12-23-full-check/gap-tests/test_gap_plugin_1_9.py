"""The plan however the distribution of pytest-xdist is asked for: the test of plugin-1-3, whose last two cases have no -n."""
from __future__ import annotations

import pytest


@pytest.mark.parametrize(
    "args",
    [
        *(
            pytest.param(["-n", "2", "--dist", dist], id=f"-n and --dist {dist}")
            for dist in ["load", "each", "loadscope", "loadfile", "loadgroup", "worksteal"]
        ),
        pytest.param(["--dist", "load", "--tx", "2*popen"], id="--dist load and --tx without -n"),
        pytest.param(["--dist", "loadfile", "--tx", "2*popen"], id="--dist loadfile and --tx without -n"),
    ],
)
def test_plan_is_printed_however_distribution_is_asked_for(pytester, run, args):
    pytester.makeini("[pytest]\nwaves = install web\nwaves_default = web\n")
    pytester.makepyfile(
        test_a="""
            import pytest


            @pytest.mark.wave("install")
            def test_a1():
                pass


            def test_a2():
                pass
        """
    )

    result = run("--waves-plan", *args)

    # Distribution is turned off, so this process collects the tests and has the plan to show.
    assert result.no_plan == []
    assert result.plan == {
        "install": [("test_a.py", ["test_a.py::test_a1"])],
        "web": [("test_a.py", ["test_a.py::test_a2"])],
    }
    assert result.workers == []
    assert result.order == []
    assert result.ret == pytest.ExitCode.OK
