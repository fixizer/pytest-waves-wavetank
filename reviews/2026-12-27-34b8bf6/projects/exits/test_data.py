import sys

import pytest

pytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)


def test_quick():
    pass


class TestRows:
    def pytest_generate_tests(self, metafunc):
        sys.exit("rows.csv is missing, run fetch first")

    def test_row(self, row):
        pass
