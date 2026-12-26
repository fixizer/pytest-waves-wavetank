import pytest
TRY = []
def test_ops(renamed, subtests):
    TRY.append(1)
    for name in ("GET /orders", "GET /users"):
        with renamed(name), subtests.test(name):
            assert len(TRY) > 1
