import pytest
import schemathesis
from hypothesis import settings

pytestmark = pytest.mark.wave("setup")
OK = {"200": {"description": "ok"}}
RAW = {"openapi": "3.0.2", "info": {"title": "t", "version": "1"},
       "paths": {"/orders": {"get": {"responses": OK}}, "/users": {"get": {"responses": OK}}}}


@pytest.fixture
def api_schema():
    schema = schemathesis.openapi.from_dict(RAW)
    schema.config.update(base_url="http://127.0.0.1:1")
    return schema


schema = schemathesis.pytest.from_fixture("api_schema")


@schema.parametrize()
@settings(max_examples=1, database=None)
def test_api(case):
    assert case.path != "/orders"
