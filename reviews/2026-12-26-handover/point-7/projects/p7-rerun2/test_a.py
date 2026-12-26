import pytest
TRY = []
def test_ops(renamed, subtests):
    """Fails itself as well in its first attempt, so that it is run again."""
    TRY.append(1)
    for name in ("GET /orders", "GET /users"):
        with renamed(name), subtests.test(name):
            assert len(TRY) > 1
    assert len(TRY) > 1
