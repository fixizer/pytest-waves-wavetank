"""Has the session collect some more files at the end, and puts their tests behind the others."""
import os
import pytest
if os.environ.get("HOW") == "loop":
    # a tryfirst pytest_runtestloop of the project: it adds the smoke tests of another directory before the first test starts
    @pytest.hookimpl(tryfirst=True)
    def pytest_runtestloop(session):
        first = list(session.items)
        session.items = first + session.perform_collect(["db"])
else:
    @pytest.hookimpl(tryfirst=True)
    def pytest_collection(session):
        first = session.perform_collect(["app"])
        session.items = first + session.perform_collect(["db"])
        return True
