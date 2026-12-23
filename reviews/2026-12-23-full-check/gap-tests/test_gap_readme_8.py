"""Gap test for readme-8: the marker xdist_group has no effect on the groups.

Would go into tests/test_parallel.py or tests/test_classification.py.
"""
from __future__ import annotations

import pytest


@pytest.mark.parametrize(
    "run, options",
    [
        pytest.param("sequential", [], id="sequential"),
        pytest.param("parallel", [], id="parallel"),
        # The mode of pytest-xdist for which the marker is made.
        pytest.param("parallel", ["--dist", "loadgroup"], id="parallel-loadgroup"),
    ],
    indirect=["run"],
)
def test_xdist_group_marker_forms_no_group(pytester, run, options):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    # The marker would divide each module and join tests of both.
    source = """
        import pytest


        @pytest.mark.xdist_group("one")
        def test_1():
            pass


        @pytest.mark.xdist_group(name="two")
        def test_2():
            pass


        def test_3():
            pass
    """
    pytester.makepyfile(test_a=source, test_b=source)
    groups = {f"test_{name}.py": [f"test_{name}.py::test_{n}" for n in (1, 2, 3)] for name in "ab"}

    result = run(*options)

    # With --dist loadgroup, pytest-xdist 3.8.0 itself adds "@one" to the node ids with pytest before 9.2 (open item 9).
    def plain(nodeid):
        return nodeid.partition("@")[0]

    # Without a wave_group marker the tests are grouped by module, as they are without the marker xdist_group.
    assert result.ret == pytest.ExitCode.OK
    assert {plain(nodeid): waves["group"] for (nodeid, _), waves in result.attributes.items()} == {
        nodeid: {"kind": "module", "key": module} for module, tests in groups.items() for nodeid in tests
    }
    orders = [[plain(nodeid) for nodeid in order] for order in result.worker_orders]
    # In a parallel run, one worker runs each module.
    assert orders == (list(groups.values()) if run.parallel else [groups["test_a.py"] + groups["test_b.py"]])
