from sybil import Sybil
from sybil.parsers.rest import DocTestParser
import pytest

pytest_collect_file = Sybil(parsers=[DocTestParser()], patterns=["*.rst", "*.py"]).pytest()


def pytest_runtest_logreport(report):
    if report.when == "call":
        print()
        print("GROUP", report.nodeid, report.waves["group"], report.outcome)
