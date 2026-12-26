import pytest


class Suites(pytest.Collector):
    def collect(self):
        yield pytest.Module.from_parent(self, path=self.path.parent / "checks.py")


def pytest_collect_file(file_path, parent):
    if file_path.name == "all.suite":
        return Suites.from_parent(parent, name=file_path.name, path=file_path, nodeid=file_path.name)
