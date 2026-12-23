"""BUG in 322bc21 (fails on the unchanged code): a group by class with tests in a collector that a plugin makes in the class."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

BLOCK = """
import pytest


class Test(pytest.Item):
    def runtest(self):
        pass


class Block(pytest.Collector):
    def collect(self):
        yield Test.from_parent(self, name="inside")


def pytest_pycollect_makeitem(collector, name, obj):
    if name.startswith("block_"):
        return Block.from_parent(collector, name=name)
"""


@BOTH
@pytest.mark.parametrize("selection", [("-k", "test_1"), ("test_k.py::TestK::test_1",)], ids=["-k", "node id"])
def test_test_in_a_block_inside_the_class_is_a_test_of_its_group(pytester, run, selection):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makeconftest(BLOCK)
    pytester.makepyfile(
        test_k="""
        import pytest


        @pytest.mark.wave_group(by="class", no_partial_selection=True)
        class TestK:
            def test_1(self):
                pass

            def block_one(self):
                pass
        """
    )

    # The plan shows both tests in the group of the class.
    inside = "test_k.py::TestK::block_one::inside"
    assert run("--waves-plan").plan == {
        "main": [("test_k.py::TestK (no partial selection)", ["test_k.py::TestK::test_1", inside])]
    }
    result = run(*selection)
    assert (result.ret, len(result.errors)) == (pytest.ExitCode.USAGE_ERROR, 1), (result.ret, result.outcomes)
    assert "allows no partial selection" in result.errors[0] and f"leaves out {inside}:" in result.errors[0]
