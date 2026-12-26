"""A failed report of something that is no test, made in the process that runs the tests, after the first of them."""
import pytest

DONE = []

def pytest_configure(config):
    global CONFIG
    CONFIG = config

def pytest_runtest_logfinish(nodeid):
    in_controller = CONFIG.pluginmanager.hasplugin("dsession")
    if not DONE and not in_controller:
        DONE.append(1)
        report = pytest.TestReport("services::check", ("services", 0, "check"), {}, "failed", "the service is down", "call", [], 0.0, 0.0, 0.0)
        CONFIG.hook.pytest_runtest_logreport(report=report)
