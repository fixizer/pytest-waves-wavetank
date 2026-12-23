"""Gap test for classify-2-5: the key of a group by function is the node id of the function, not its __name__.

Would go into tests/test_classification.py, beside test_group_by_function.
"""
from __future__ import annotations

import pytest

#: Tests whose function object has another name than the test: each project has two parametrized functions.
OTHER_NAMES = {
    "a decorator without functools.wraps": """
        import pytest


        def logged(function):
            def wrapper(case):
                function(case)

            return wrapper


        @pytest.mark.wave_group(by="function")
        @pytest.mark.parametrize("case", [1, 2])
        @logged
        def test_1(case):
            pass


        @pytest.mark.wave_group(by="function")
        @pytest.mark.parametrize("case", [1, 2])
        @logged
        def test_2(case):
            pass
    """,
    "a second name of the same function": """
        import pytest


        @pytest.mark.wave_group(by="function")
        @pytest.mark.parametrize("case", [1, 2])
        def test_1(case):
            pass


        test_2 = test_1
    """,
}


@pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)
@pytest.mark.parametrize("source", OTHER_NAMES.values(), ids=list(OTHER_NAMES))
def test_group_by_function_is_keyed_by_the_node_id_of_the_function(pytester, run, source):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(test_a=source)
    groups = [(f"test_a.py::{name}", [f"test_a.py::{name}[{case}]" for case in (1, 2)]) for name in ("test_1", "test_2")]

    # pytest collects two functions, each with node ids of its own, whatever name their function object has.
    assert run("--waves-plan").plan == {"main": groups}
    result = run()

    assert result.ret == pytest.ExitCode.OK
    assert {nodeid: waves["group"] for (nodeid, when), waves in result.attributes.items() if when == "call"} == {
        nodeid: {"kind": "function", "key": key} for key, tests in groups for nodeid in tests
    }
    # So they are two groups: in a parallel run each goes to a worker of its own.
    tests = [nodeids for _, nodeids in groups]
    assert result.worker_orders == (tests if run.parallel else [tests[0] + tests[1]])
