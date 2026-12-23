"""Gap classify-1-6: with by="function" each function is a group, also where a name in its node id holds a "["."""
from __future__ import annotations

import pytest

pytestmark = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

BY_FUNCTION = """
    import pytest

    pytestmark = pytest.mark.wave_group(by="function")


    @pytest.mark.parametrize("value", [1, 2])
    def test_cases(value):
        pass


    def test_single():
        pass
"""


@pytest.mark.parametrize("path", ["shop[eu]/test_it", "test_it[eu]"], ids=["directory", "file"])
def test_group_by_function_below_a_name_with_a_bracket(pytester, run, path):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makepyfile(**{path: BY_FUNCTION})
    cases, single = f"{path}.py::test_cases", f"{path}.py::test_single"

    # The key is the node id of the function without the parameters of its cases: only their "[" ends it.
    assert run("--waves-plan").plan == {
        "main": [(cases, [f"{cases}[1]", f"{cases}[2]"]), (single, [single])],
    }

    result = run()

    assert result.ret == pytest.ExitCode.OK
    groups = {test: waves["group"] for (test, when), waves in result.attributes.items() if when == "call"}
    assert groups == {
        f"{cases}[1]": {"kind": "function", "key": cases},
        f"{cases}[2]": {"kind": "function", "key": cases},
        single: {"kind": "function", "key": single},
    }
    # Two functions are two groups, and at the start each of the two workers gets a group of its own.
    if run.parallel:
        assert result.worker_of(f"{cases}[1]") == result.worker_of(f"{cases}[2]") != result.worker_of(single)
