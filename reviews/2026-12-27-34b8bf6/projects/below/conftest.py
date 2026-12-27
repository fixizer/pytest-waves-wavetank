import pytest


@pytest.hookimpl(wrapper=True)
def pytest_collect_file(file_path, parent):
    collectors = yield
    if file_path.name != "smoke.txt":
        return collectors
    module = pytest.Module.from_parent(parent, path=parent.path / "shared" / "deep" / "test_checks.py")
    return [pytest.Function.from_parent(module, name="test_1")]
