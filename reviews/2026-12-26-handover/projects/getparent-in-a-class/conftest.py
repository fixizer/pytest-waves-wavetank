import pytest


class ExampleItem(pytest.Item):
    """As the tests of sybil: it answers getparent itself."""

    def getparent(self, cls):
        if cls is pytest.Module:
            return self.parent
        if cls is pytest.Session:
            return self.session

    def runtest(self):
        pass

    def reportinfo(self):
        return self.path, None, self.name


def pytest_pycollect_makeitem(collector, name, obj):
    if name == "example":
        return ExampleItem.from_parent(collector, name="example")


def pytest_collection_modifyitems(items):
    for item in list(items):
        if item.path.name == "test_s.py" and item.name == "test_1":
            items.append(ExampleItem.from_parent(item.parent.parent, name="status"))


def pytest_runtest_logreport(report):
    if report.when == "setup":
        print("\nGROUP", report.nodeid, report.waves["group"])
