import pytest


def pytest_collection_finish(session):
    last = session.items[-1]
    session.items.append(pytest.Function.from_parent(last.parent, name='test_new', callobj=new))


def new():
    raise RuntimeError('it runs')
