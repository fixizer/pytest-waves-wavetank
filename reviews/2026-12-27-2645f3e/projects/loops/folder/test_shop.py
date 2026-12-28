import pytest

pytestmark = pytest.mark.wave_group(by="class", no_partial_selection=True)


class TestCart:
    directory = "."

    def test_add(self):
        pass

    def test_remove(self):
        pass


def test_login():
    pass
