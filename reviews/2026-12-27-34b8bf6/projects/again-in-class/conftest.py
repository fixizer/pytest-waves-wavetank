import pytest


class Second(pytest.Collector):
    def collect(self):
        yield self.getparent(pytest.Module)


def pytest_collection_modifyitems(session, items):
    items.extend(session.genitems(Second.from_parent(items[0].parent, name="second")))
