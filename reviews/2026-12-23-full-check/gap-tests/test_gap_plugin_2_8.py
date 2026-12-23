"""Blocked and stopped tests with a skip marker of their own (README, Behavior and Reports)."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

FAILING, GROUP = "test_a.py::test_failing", {"kind": "module", "key": "test_a.py"}
#: The tests that pytest itself would skip, or report as expected failures without running them.
OWN = ["test_skip", "test_skipif", "test_xfail_not_run"]


@pytest.mark.parametrize(
    "module, reason, skip",
    [
        pytest.param(
            "test_b.py",
            "wave 'b' is blocked: wave 'a' failed",
            {"kind": "blocked", "cause": {"wave": "a", "group": None, "test": None}},
            id="blocked",
        ),
        pytest.param(
            "test_a.py",
            f"group 'test_a.py' is stopped: {FAILING} failed",
            {"kind": "stopped", "cause": {"wave": "a", "group": GROUP, "test": FAILING}},
            id="stopped",
        ),
    ],
)
def test_test_with_a_skip_marker_of_its_own_is_skipped_as_blocked_or_stopped(pytester, run, module, reason, skip):
    pytester.makeini("[pytest]\nwaves = a b\n")
    own = """
        @pytest.mark.skip(reason="mine")
        def test_skip():
            pass


        @pytest.mark.skipif(True, reason="mine")
        def test_skipif():
            pass


        @pytest.mark.xfail(run=False, reason="mine")
        def test_xfail_not_run():
            pass
    """
    pytester.makepyfile(
        test_a=f"""
        import pytest

        pytestmark = [pytest.mark.wave("a"), pytest.mark.wave_group(by="module", stop_on_failure=True)]


        def test_failing():
            assert False

        {own if module == "test_a.py" else ""}
        """,
        test_b=f"""
        import pytest

        pytestmark = pytest.mark.wave("b")


        def test_plain():
            pass

        {own if module == "test_b.py" else ""}
        """,
    )

    result = run()

    # pytest-waves skips a test of a blocked wave or of a stopped group whatever its own markers say: the
    # reason and the attribute give the block or the stop, not the reason of the marker.
    tests = [f"{module}::{name}" for name in OWN]
    assert {test: result.outcomes[test] for test in tests} == dict.fromkeys(tests, "skipped")
    assert {test: result.skip_reasons[test] for test in tests} == dict.fromkeys(tests, reason)
    assert {test: result.attributes[(test, "setup")]["skip"] for test in tests} == dict.fromkeys(tests, skip)
