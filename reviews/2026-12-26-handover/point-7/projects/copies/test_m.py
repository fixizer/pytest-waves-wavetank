"""Two cases of test_a have one node id.  The first fails for good, the second fails once and passes when it is run again."""
import pathlib

import pytest

SEEN = {}


@pytest.mark.wave("setup")
@pytest.mark.parametrize("x", ["1-2", "2"], ids=["1-2", "2"])
@pytest.mark.parametrize("y", ["3", "3-1"], ids=["3", "3-1"])
def test_a(x, y):
    """creates"""
    if (x, y) not in (("1-2", "3"), ("2", "3-1")):
        return
    SEEN[x, y] = SEEN.get((x, y), 0) + 1
    assert list(SEEN).index((x, y)) == 1 and SEEN[x, y] == 2


def test_b():
    pathlib.Path("ran-b").touch()
