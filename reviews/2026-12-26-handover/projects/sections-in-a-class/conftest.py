import pytest


class Section(pytest.Collector):
    def of(self, made):
        self.made = made
        return self

    def collect(self):
        return self.made


class Files(pytest.Class):
    """A class in no file, which has the module in it and sorts its tests into sections; test_3 is left out on purpose."""

    def _getobj(self):
        return type("Files", (), {})

    def collect(self):
        module = pytest.Module.from_parent(self, path=self.path / "checks.py")
        tests = {test.name: test for test in module.collect()}
        return [Section.from_parent(self, name=name).of([tests[test]]) for name, test in [("fast", "test_1"), ("slow", "test_2")]]


def pytest_collect_file(file_path, parent):
    return Files.from_parent(parent, name="Files") if file_path.name == "files.txt" else None
