import pytest
pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)
def test_ops(renamed, subtests):
    for name in ("GET /orders", "GET /users"):
        with renamed(name), subtests.test(name):
            assert name != "GET /orders"
def test_after(): pass
