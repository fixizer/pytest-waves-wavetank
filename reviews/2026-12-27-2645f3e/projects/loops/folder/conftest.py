"""A class with ``directory`` runs the test files of that directory as well, below it, so with its fixtures."""
import pytest


class TestsOfDirectory(pytest.Collector):
    def collect(self):
        for path in sorted(self.path.glob("test_*.py")):
            yield pytest.Module.from_parent(self, path=path)


def pytest_pycollect_makeitem(collector, name, obj):
    if name == "directory":
        return TestsOfDirectory.from_parent(collector, name=obj, path=collector.path.parent / obj)
