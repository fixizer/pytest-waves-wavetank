"""BUG in 322bc21 (fails on the unchanged code): the key of a module group is cut at the first "::" of the node id.

A directory whose name holds "::" (allowed on Linux and macOS) makes the modules below it, and below every
directory whose name begins the same up to "::", one group.
"""
from __future__ import annotations

import pytest

BOTH = pytest.mark.parametrize("run", ["sequential", "parallel"], indirect=True)


def project(pytester, first: str, second: str) -> None:
    pytester.makeini("[pytest]\nwaves = main\nwaves_default = main\n")
    for name, source in {"test_m.py": first, "test_n.py": second}.items():
        directory = pytester.path / "a::b"
        directory.mkdir(exist_ok=True)
        (directory / name).write_text(source)


@BOTH
def test_each_module_is_a_group_with_its_node_id_as_the_key(pytester, run):
    project(pytester, "def test_a():\n    pass\n", "def test_n():\n    pass\n")

    assert run("--waves-plan").plan == {
        "main": [("a::b/test_m.py", ["a::b/test_m.py::test_a"]), ("a::b/test_n.py", ["a::b/test_n.py::test_n"])]
    }


@BOTH
def test_two_modules_do_not_disagree_on_stop_on_failure(pytester, run):
    marker = 'import pytest\n\npytestmark = pytest.mark.wave_group(by="module", stop_on_failure=True)\n\n\n'
    project(pytester, marker + "def test_a():\n    pass\n", "def test_n():\n    pass\n")

    result = run()
    assert (result.ret, result.errors) == (pytest.ExitCode.OK, [])


@BOTH
def test_partial_selection_is_an_error(pytester, run):
    marker = 'import pytest\n\npytestmark = pytest.mark.wave_group(by="module", no_partial_selection=True)\n\n\n'
    project(pytester, marker + "def test_a():\n    pass\n\n\ndef test_b():\n    pass\n", "def test_n():\n    pass\n")

    result = run("-k", "test_a")
    assert result.ret == pytest.ExitCode.USAGE_ERROR, (result.ret, result.outcomes)
