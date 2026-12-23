"""The test list that a worker sends (architecture section 3, Parallel run, step 2)."""
from __future__ import annotations

import pytest


class Lists:
    """Plugin of the inner run's controller: keeps the test list that each worker sends when its collection has finished."""

    def __init__(self) -> None:
        self.sent: dict[str, list[str]] = {}

    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(self, node, ids) -> None:
        self.sent[node.workerinput["workerid"]] = list(ids)


def test_test_list_that_a_worker_sends_is_in_run_order(pytester, run):
    pytester.makeini("[pytest]\nwaves = first second\n")
    # In the files, a test of the second wave comes first, and the named group is spread over both modules.
    pytester.makepyfile(
        test_a="""
            import pytest


            @pytest.mark.wave("second")
            def test_a1():
                pass


            @pytest.mark.wave("first")
            @pytest.mark.wave_group("database")
            def test_a2():
                pass


            @pytest.mark.wave("first")
            def test_a3():
                pass
        """,
        test_b="""
            import pytest


            @pytest.mark.wave("first")
            @pytest.mark.wave_group("database")
            def test_b1():
                pass
        """,
    )
    lists = Lists()

    result = run("-n", "2", plugins=[lists])

    # Each worker orders its tests before pytest-xdist sends their list, so the list is that of a sequential
    # run: wave after wave, and within a wave group after group.  The scheduler would run the tests in the
    # same order from any list, so the reports do not show what the list was.
    assert result.ret == pytest.ExitCode.OK
    in_run_order = ["test_a.py::test_a2", "test_b.py::test_b1", "test_a.py::test_a3", "test_a.py::test_a1"]
    assert lists.sent == {"gw0": in_run_order, "gw1": in_run_order}
    assert run().order == in_run_order
