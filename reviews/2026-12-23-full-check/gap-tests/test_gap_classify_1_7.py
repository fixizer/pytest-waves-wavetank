"""Gap classify-1-7: a group by function is the function as pytest collects it, not the Python function behind it."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: Tests that share one Python function, or its qualified name: the source and the groups, by their keys.
SHARED = {
    "a method that two classes inherit": (
        """
        class Base:
            @pytest.mark.parametrize("n", [1, 2])
            def test_x(self, n):
                pass


        class TestPg(Base):
            pass


        class TestSqlite(Base):
            pass
        """,
        {
            "test_m.py::TestPg::test_x": ["test_m.py::TestPg::test_x[1]", "test_m.py::TestPg::test_x[2]"],
            "test_m.py::TestSqlite::test_x": ["test_m.py::TestSqlite::test_x[1]", "test_m.py::TestSqlite::test_x[2]"],
        },
    ),
    "functions that one decorator wraps": (
        """
        def logged(function):
            def wrapper():
                function()

            return wrapper


        @logged
        def test_a():
            pass


        @logged
        def test_b():
            pass
        """,
        {"test_m.py::test_a": ["test_m.py::test_a"], "test_m.py::test_b": ["test_m.py::test_b"]},
    ),
}


@BOTH
@pytest.mark.parametrize("case", list(SHARED))
def test_group_by_function_is_the_function_as_it_is_collected(pytester, run, case):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    source, groups = SHARED[case]
    head = 'import pytest\n\npytestmark = pytest.mark.wave_group(by="function")\n\n\n'
    pytester.makepyfile(test_m=head + "\n".join(line[8:] for line in source.strip("\n").splitlines()))

    # Two functions of the collection are two groups, each with its own node id, without the parameters, as its key.
    assert run("--waves-plan").plan == {"main": list(groups.items())}
    result = run()
    assert result.ret == pytest.ExitCode.OK
    assert {nodeid: waves["group"] for (nodeid, when), waves in result.attributes.items() if when == "call"} == {
        test: {"kind": "function", "key": key} for key, tests in groups.items() for test in tests
    }
