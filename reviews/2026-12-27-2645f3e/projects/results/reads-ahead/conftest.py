"""At most two tests of each kind ("small", "large") in all files together: the collector asks what pytest has taken already."""
import pytest

TAKEN = {"small": 0, "large": 0}


class Case(pytest.Item):
    def runtest(self):
        pass


class Cases(pytest.File):
    def collect(self):
        for number, kind in enumerate(self.path.read_text().split()):
            if TAKEN[kind] < 2:
                yield Case.from_parent(self, name=f"{kind}_{number}")


def pytest_collect_file(file_path, parent):
    if file_path.suffix == ".cases":
        return Cases.from_parent(parent, path=file_path)


def pytest_make_collect_report(collector):
    if isinstance(collector, Cases):
        return pytest.CollectReport(collector.nodeid, "passed", None, collector.collect())


def pytest_itemcollected(item):
    if isinstance(item, Case):
        TAKEN[item.name.split("_")[0]] += 1
