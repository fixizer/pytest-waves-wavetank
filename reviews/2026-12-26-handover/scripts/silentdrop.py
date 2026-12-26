"""Leaves tests out as pytest-shard does: it changes the list and tells pytest nothing."""


def pytest_addoption(parser):
    parser.addoption("--silent-drop", action="append", default=[])


def pytest_collection_modifyitems(config, items):
    items[:] = [item for item in items if item.nodeid not in config.getoption("silent_drop")]
