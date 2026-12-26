import os, pytest
pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)
def test_ops(renamed, subtests):
    with renamed("GET /orders"), subtests.test("x"):
        assert 0
    with renamed("GET /users"):
        os._exit(3)
def test_after(): pass
