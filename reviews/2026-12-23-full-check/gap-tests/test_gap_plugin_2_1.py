"""Gap plugin-2-1: the reports of a run that pytest-waves leaves alone have no attribute waves, not even with None."""
from __future__ import annotations

import pytest


class WhichReportsHaveTheAttribute:
    """A plugin of the inner run: it notes for each test report whether it has the attribute waves, whatever its value."""

    def __init__(self):
        self.found = {}

    def pytest_runtest_logreport(self, report):
        self.found[report.nodeid, report.when] = "waves" in vars(report)


@pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)
@pytest.mark.parametrize(
    "marker, args",
    [
        pytest.param("", [], id="no setting and no marker"),
        # Only the selected tests count (concept section 4).
        pytest.param('@pytest.mark.wave("a")', ["-k", "not test_other"], id="a marker on a test left out"),
    ],
)
def test_reports_of_a_run_that_is_left_alone_do_not_have_the_attribute(pytester, run, marker, args):
    pytester.makeini("[pytest]\n")
    pytester.makepyfile(
        test_a="""
            import pytest


            def test_pass():
                pass


            def test_fail():
                assert False


            @pytest.mark.skip(reason="mine")
            def test_skip():
                pass
        """,
        test_b=f"""
            import pytest


            {marker}
            def test_other():
                pass
        """,
    )
    attribute = WhichReportsHaveTheAttribute()

    result = run(*args, plugins=[attribute])

    # A plugin that writes every attribute of a report, such as pytest-reportlog, writes none of pytest-waves here.
    # Run.attributes cannot tell a report without the attribute from one that has it with the value None.
    assert result.outcomes["test_a.py::test_fail"] == "failed"
    phases = ["setup", "call", "teardown"]
    ran = ["test_a.py::test_pass", "test_a.py::test_fail"] + ([] if args else ["test_b.py::test_other"])
    assert attribute.found == {(nodeid, when): False for nodeid in ran for when in phases} | {
        ("test_a.py::test_skip", when): False for when in ("setup", "teardown")
    }
