import pytest


def test_a():
    pass


class TestSlow:
    pytestmark = "slow"

    def test_b(self):
        pass
