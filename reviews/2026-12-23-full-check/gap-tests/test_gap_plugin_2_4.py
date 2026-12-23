"""plugin-2-4: any collector that fails to collect for the check is a configuration error.  Belongs in test_whole.py."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: A plugin's collector inside a module, of the base class BASE and not a class, whose collection fails.
BROKEN_BLOCK = """
import pytest


class Block(BASE):
    def collect(self):
        raise ValueError("the block is broken")


def pytest_pycollect_makeitem(collector, name, obj):
    if name.startswith("block_"):
        return Block.from_parent(collector, name=name, **ARGUMENTS)
"""


@BOTH
@pytest.mark.parametrize(
    "base, arguments",
    [
        ("pytest.Collector", "{}"),
        # As the describe blocks of pytest-describe are.
        ("pytest.Module", '{"path": collector.path, "nodeid": f"{collector.nodeid}::{name}"}'),
    ],
    ids=["a plain collector", "a module inside the module"],
)
def test_collector_of_a_plugin_that_fails_to_collect_for_the_check_is_a_configuration_error(
    pytester, run, base, arguments
):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makeconftest(BROKEN_BLOCK.replace("BASE", base).replace("ARGUMENTS", arguments))
    pytester.makepyfile(
        test_m="""
        import pytest

        pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


        def test_a():
            pass


        def block_one():
            pass
        """
    )

    # The node id leaves the block out, and the check collects it.  Its tests are unknown, so test_a alone could
    # be a partial selection: the run ends with the error that names the collector and what it failed with.
    result = run("test_m.py::test_a")
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert result.outcomes == {}
    assert len(result.errors) == 1, result.errors
    assert result.errors[0].startswith("ERROR: test_m.py::block_one: "), result.errors
    assert "failed to collect" in result.errors[0] and "the block is broken" in result.errors[0], result.errors
