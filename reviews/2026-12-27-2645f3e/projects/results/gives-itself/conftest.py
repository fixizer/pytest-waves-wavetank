"""A collector beside the tests whose report, an iterator, gives itself.  Nothing of pytest-waves."""
import pytest


class Notes(pytest.Collector):
    def collect(self):
        return [self]


@pytest.hookimpl(tryfirst=True)
def pytest_make_collect_report(collector):
    if isinstance(collector, Notes):
        return pytest.CollectReport(collector.nodeid, "passed", None, iter(collector.collect()))


def pytest_pycollect_makeitem(collector, name):
    if name == "notes":
        return Notes.from_parent(collector, name=name)
