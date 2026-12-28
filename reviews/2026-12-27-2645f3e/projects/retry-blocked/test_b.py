import pytest

pytestmark = pytest.mark.wave("main")

RUNS = []


def test_b():
    RUNS.append(1)
    assert len(RUNS) > 1
