"""A project that collects *.csv, and that gives a line with "more" a second test when pytest comes to it."""
from collections import UserList

import pytest


class Lines(UserList):
    """The tests of one file."""


class Line(pytest.Item):
    def runtest(self):
        assert self.name


class Csv(pytest.File):
    def collect(self):
        return []


def pytest_collect_file(file_path, parent):
    if file_path.suffix == ".csv":
        return Csv.from_parent(parent, path=file_path)


def pytest_make_collect_report(collector):
    if isinstance(collector, Csv):
        collector.lines = Lines(Line.from_parent(collector, name=line) for line in collector.path.read_text().split())
        return pytest.CollectReport(collector.nodeid, "passed", None, collector.lines)


def pytest_itemcollected(item):
    if isinstance(item, Line) and item.name == "two":
        item.parent.lines.append(Line.from_parent(item.parent, name="two-again"))
