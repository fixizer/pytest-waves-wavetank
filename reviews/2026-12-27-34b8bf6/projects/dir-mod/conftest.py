import pytest


@pytest.hookimpl(wrapper=True)
def pytest_collect_file(file_path, parent):
    made = yield
    if file_path.name == "test_top.py":
        module = made[0]
        return [*made, pytest.Dir.from_parent(module, path=file_path.parent / "extra")]
    return made
