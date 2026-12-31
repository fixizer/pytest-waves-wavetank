"""e11: subwaves where a run does not go its usual way: a test that a plugin runs again, -x, --maxfail, the crash of a worker, another order.

waves = ["a/{1, 2}", "b/{1, 2}", "c"], one module each.

Usage: python e11_ends.py PYTHON SRC   (PYTHON has pytest-rerunfailures)
"""
from __future__ import annotations

import sys

import scen

SRC = scen.start(*sys.argv[1:3])
PROJECT = scen.WORK / "e11"
PLACES = {"a1": "a/1", "a2": "a/2", "b1": "b/1", "b2": "b/2", "c": "c"}


def project(body: dict[str, str], conftest: str) -> dict[str, str]:
    files = {"pyproject.toml": '[tool.pytest]\nwaves = ["a/{1, 2}", "b/{1, 2}", "c"]\n'}
    for name, wave in PLACES.items():
        first = body.get(name, f"step({name!r}, 0.05)")
        files[f"tests/test_{name}.py"] = f"""
import os, pytest
from scenlib import step
pytestmark = pytest.mark.wave({wave!r})
def test_one():
    {first}
def test_two(): step('{name}_two', 0.05)
"""
    if conftest:
        files["tests/conftest.py"] = conftest
    return files


def case(title: str, body: dict[str, str], args: list[str], modes=("seq", "-n 3"), conftest: str = "") -> None:
    print("##", title)
    for mode in modes:
        scen.make(PROJECT, project(body, conftest))
        result = scen.run(PROJECT, [*([] if mode == "seq" else mode.split()), *args], src=SRC)
        print(f"  [{mode}] exit {result['exit']}: {scen.outcome_line(result)}")
        for reason in sorted({value for value in result["reasons"].values() if value}):
            print("     ", reason)
        for line in result["out"].splitlines():
            if line.startswith(("ERROR", "INTERNALERROR", "!!!")) or "crashed" in line:
                print("     ", line[:260])


ONCE = """n = os.environ['SCEN_LOG'] + '.once'
    first = not os.path.exists(n)
    open(n, 'w').close()
    assert not first"""
ORDER = """
import pytest
@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    items = {items}
    for item in items:
        item.config.hook.pytest_runtest_protocol(item=item, nextitem=None)
    return True
"""
case("a/1 fails once and passes when it is run again: everything runs", {"a1": ONCE}, ["--reruns", "1"])
case("a/1 fails both times: a/2 is blocked by a/1, b and c by a", {"a1": "assert False"}, ["--reruns", "1"])
case("-x, a/1 fails: the run ends, the others are not reported", {"a1": "assert False"}, ["-x"])
case("--maxfail=2, a/1 and nothing else fails: the policy", {"a1": "assert False"}, ["--maxfail=2"])
case("a worker crashes in a/1: the run ends, the others are not reported", {"a1": "os._exit(1)"}, [], modes=("-n 3",))
case("a plugin runs a/2 before a/1, without pytest-xdist: a configuration error that names the subwaves", {}, [], modes=("seq",),
     conftest=ORDER.format(items="sorted(session.items, key=lambda i: ('a1' in i.nodeid, session.items.index(i)))"))
case("a plugin runs b/2 before b/1: the same", {}, [], modes=("seq",),
     conftest=ORDER.format(items="[i for name in ('test_a', 'b2', 'b1') for i in session.items if name in i.nodeid]"))
