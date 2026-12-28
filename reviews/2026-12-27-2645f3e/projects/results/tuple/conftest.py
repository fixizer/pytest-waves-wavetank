"""A project that collects *.csv, one test a line, and a second hook that adds a check of the whole file.  Nothing of pytest-waves."""
import pytest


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
        lines = tuple(Line.from_parent(collector, name=line) for line in collector.path.read_text().split())
        return pytest.CollectReport(collector.nodeid, "passed", None, lines)
