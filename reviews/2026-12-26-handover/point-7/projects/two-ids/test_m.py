import os

import pytest

#: The marker of one of two tests that pytest gives the node id test_m.py::test_a[a-b-c].
MARKS = {"wave": [pytest.mark.wave("setup")], "group": [pytest.mark.wave_group("other")], "none": []}[os.environ["WHAT"]]


@pytest.mark.parametrize("y", [pytest.param(1, id="c"), pytest.param(2, id="b-c")])
@pytest.mark.parametrize("x", [pytest.param(1, id="a-b", marks=MARKS), pytest.param(2, id="a")])
def test_a(x, y):
    pass
