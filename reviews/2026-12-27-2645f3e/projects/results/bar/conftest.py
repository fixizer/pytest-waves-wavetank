"""A bar over the files of each directory, as tqdm makes one: it has a length, but over a generator it can be read only once."""
import pytest


class Bar:
    def __init__(self, iterable):
        self.iterable = iterable

    def __len__(self):
        return len(self.iterable) if hasattr(self.iterable, "__len__") else None

    def __bool__(self):
        return True

    def __iter__(self):
        for one in self.iterable:
            print(".", end="")
            yield one


@pytest.hookimpl(tryfirst=True)
def pytest_make_collect_report(collector):
    if isinstance(collector, pytest.Directory):
        return pytest.CollectReport(collector.nodeid, "passed", None, Bar(iter(collector.collect())))
