import pytest
pytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)
def test_login(): assert False
def test_pages(): pass
def test_logout(): pass
