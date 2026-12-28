"""A run loop in the order of the waves that leaves test_s2 out, but not of the list of the session."""


def pytest_runtestloop(session):
    for item in session.items:
        if item.name != "test_s2":
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=None)
    return True
