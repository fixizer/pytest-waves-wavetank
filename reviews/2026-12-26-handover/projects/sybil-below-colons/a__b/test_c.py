import pytest


@pytest.mark.wave_group(by="class", stop_on_failure=True, no_partial_selection=True)
class TestC:
    """
    >>> 1 + 1
    2
    """
    def test_1(self):
        pass

    def test_2(self):
        pass
