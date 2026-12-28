import pytest


class TestStore:
    @pytest.mark.wave_group(by="class", no_partial_selection=True)
    class TestCases:
        def test_1(self):
            pass

        def test_2(self):
            pass


class TestCache:
    class TestCases:
        def test_3(self):
            pass
