"""Once the last test of the wave setup is over, the tests of the wave late come next, before those of main."""


def pytest_runtest_teardown(item):
    if item.name == "test_s2":
        items = item.session.items
        items[2:] = sorted(items[2:], key=lambda one: one.path.name)
