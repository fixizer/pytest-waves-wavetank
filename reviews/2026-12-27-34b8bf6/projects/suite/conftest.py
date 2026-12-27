import pytest


class SuiteFile(pytest.File):
    def collect(self):
        return [pytest.Module.from_parent(self, path=self.path.with_name("checks.py"))]


@pytest.hookimpl(wrapper=True)
def pytest_collect_file(file_path, parent):
    collectors = yield
    if file_path.name != "all.suite":
        return collectors
    suite = SuiteFile.from_parent(parent, path=file_path)
    return [suite, pytest.Function.from_parent(suite.collect()[0], name="test_1")]
