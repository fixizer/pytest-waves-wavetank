"""Gap classify-2-3: the places of no_partial_selection hold for every group keyed by the module, also with by="class"."""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)

#: Stands in for pytest-describe (tests/test_whole.py has the same).
DESCRIBE = """
import types

import pytest


class Block(pytest.Module):
    @classmethod
    def from_parent(cls, parent, function):
        block = super().from_parent(parent=parent, path=parent.path, nodeid=f"{parent.nodeid}::{function.__name__}")
        block.name = function.__name__
        block.function = function
        return block

    def _getobj(self):
        namespace = types.ModuleType(self.function.__name__)
        namespace.__dict__.update(self.function())
        self.own_markers = list(getattr(self.function, "pytestmark", []))
        return namespace

    def funcnamefilter(self, name):
        return not name.startswith("_")

    def classnamefilter(self, name):
        return False


def pytest_pycollect_makeitem(collector, name, obj):
    if isinstance(obj, types.FunctionType) and name.startswith("describe_"):
        return Block.from_parent(collector, obj)
"""

#: The places inside the module that no selected test shows without a collection: the source, and the node id.
PLACES = {
    "on a block": (
        "@MARKER\ndef describe_block():\n    def it_works():\n        pass\n\n    return locals()\n",
        "test_m.py::describe_block",
    ),
    "on a test in a block": (
        "def describe_block():\n    @MARKER\n    def it_works():\n        pass\n\n    return locals()\n",
        "test_m.py::describe_block::it_works",
    ),
}


@BOTH
@pytest.mark.parametrize("value", ["True", "False"])
@pytest.mark.parametrize("by", ["module", "class"])
@pytest.mark.parametrize("place", list(PLACES))
def test_keyword_inside_a_block_of_a_group_keyed_by_the_module(pytester, run, place, by, value):
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    pytester.makeconftest(DESCRIBE)
    source, holder = PLACES[place]
    marker = f'pytest.mark.wave_group(by="{by}", no_partial_selection={value})'
    pytester.makepyfile(test_m="import pytest\n\n\n" + source.replace("MARKER", marker))

    # No class holds the test, so by="class" gives it the group of the module as well.
    result = run()
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
    assert len(result.errors) == 1, result.errors
    assert result.errors[0].startswith(
        "ERROR: test_m.py::describe_block::it_works: no_partial_selection of a group keyed by the module goes in the "
        f"module's pytestmark or on a test or a class directly in the module, not on {holder}: "
    )
    assert result.outcomes == {}
