"""e12: subwaves and groups: a module and a name over several subwaves, the stop of a group, whole-group selection, two tests with
one node id, a plugin that collects and runs one file after another, and Ctrl-C.

waves = ["a/{1, 2}", "b/{1, 2}", "c"].

Usage: python e12_groups.py PYTHON SRC
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import time

import scen

SRC = scen.start(*sys.argv[1:3])
PROJECT = scen.WORK / "e12"
HEAD = "import os, time, pytest\nfrom scenlib import step\n"
SHOWN = ("ERROR", "INTERNALERROR", "wave ", "  subwave", "    group", "    named group", "      tests/")


def files(tests: dict[str, str], conftest: str = "", settings: str = "") -> dict[str, str]:
    out = {"pyproject.toml": f'[tool.pytest]\nwaves = ["a/{{1, 2}}", "b/{{1, 2}}", "c"]\n{settings}'}
    out |= {f"tests/{name}.py": HEAD + text for name, text in tests.items()}
    if conftest:
        out["tests/conftest.py"] = conftest
    return out


def case(title: str, tests: dict[str, str], args: list[str] = [], modes=("seq", "-n 3"), attributes: bool = False, **options) -> None:
    print("##", title)
    for mode in modes:
        scen.make(PROJECT, files(tests, **options))
        result = scen.run(PROJECT, [*([] if mode == "seq" else mode.split()), *args], src=SRC)
        print(f"  [{mode}] exit {result['exit']}: {scen.outcome_line(result)}")
        for reason in sorted({value for value in result["reasons"].values() if value}):
            print("     ", reason)
        if attributes:
            for test, value in sorted(result["attributes"].items()):
                print("     ", scen.short(test), value)
        for line in result["out"].splitlines():
            if line.startswith(SHOWN):
                print("     ", line[:420])


def test(name: str, wave: str, body: str = "", group: str = "") -> str:
    return f"{group}@pytest.mark.wave({wave!r})\ndef test_{name}(): {body or f'step({name!r}, 0.05)'}\n"


module = test("one", "a/1") + test("two", "a/2") + test("three", "b/1") + test("four", "a/1")
case("one module over three subwaves: three groups, each in its subwave", {"test_m": module}, ["--waves-plan"], modes=("seq",))
failing = test("one", "a/1", "assert False") + module.partition("def test_one(): step('one', 0.05)\n")[2]
case("the same, a test of a/1 fails", {"test_m": failing}, attributes=True)
DB = "@pytest.mark.wave_group('db')\n"
named = {f"test_{m}": test(f"{m}1", "a/1", group=DB) + test(f"{m}2", "a/2", group=DB) for m in "xy"}
case("one name in two subwaves: two groups", named, ["--waves-plan"], modes=("seq",))
stop = "pytestmark = pytest.mark.wave_group('db', stop_on_failure=True)\n"
stop += test("s1", "a/1", "assert False") + test("s2", "a/1") + test("s3", "a/2") + test("s4", "a/2")
case("the stop of a group in a/1, which continues: the group of the same name in a/2 runs; the cause has the wave a/1",
     {"test_s": stop}, attributes=True, settings='waves_continue_on_failure = ["a/1"]\n')
whole = "pytestmark = pytest.mark.wave_group(by='module', no_partial_selection=True)\n"
whole += test("w1", "a/1") + test("w2", "a/1") + test("w3", "a/2")
case("whole-group selection: all of the module in a/1, none in a/2: runs", {"test_w": whole}, ["-k", "w1 or w2"])
case("whole-group selection: one of two in a/1: the configuration error", {"test_w": whole}, ["-k", "w1 or w3"])
twice = """
@pytest.mark.parametrize('q', [pytest.param(1, id='y-z', marks=pytest.mark.wave('a/1')), pytest.param(2, id='z', marks=pytest.mark.wave('a/2'))])
@pytest.mark.parametrize('p', [pytest.param(1, id='x'), pytest.param(2, id='x-y')])
def test_d(p, q): pass
"""
case("two selected tests with one node id in two subwaves: the configuration error", {"test_d": twice})
FILE_BY_FILE = """
import pytest
@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    for name in sorted({item.nodeid.split('::')[0] for item in session.items}):
        session.perform_collect([name])
        for item, later in zip(session.items, [*session.items[1:], None]):
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=later)
    return True
"""
each = {f"test_{n}": f"pytestmark = pytest.mark.wave({wave!r})\ndef test_one(): {body}\n"
        for n, wave, body in [("1", "a/1", "assert False"), ("2", "a/2", "pass"), ("3", "b/1", "pass"), ("4", "c", "pass")]}
case("a plugin has the session collect and run one file after another, a/1 fails: a/2 blocked by a/1, b/1 and c by a", each,
     modes=("seq",), conftest=FILE_BY_FILE)
case("the same, a continues", each, modes=("seq",), conftest=FILE_BY_FILE, settings='waves_continue_on_failure = ["a"]\n')

print("## Ctrl-C while a/1 runs: the run ends, nothing of the later subwaves runs or is reported")
LONG = """
pytestmark = pytest.mark.wave('a/1')
def test_one():
    open(os.environ['SCEN_LOG'] + '.up', 'w').close()
    time.sleep(8)
"""
for mode in ([], ["-n", "3"]):
    scen.make(PROJECT, files({"test_1": LONG, "test_2": test("two", "a/2"), "test_3": test("three", "b/1")}))
    log = PROJECT / "run.log"
    up = PROJECT / "run.log.up"
    process = subprocess.Popen(
        [scen.PYTHON, "-m", "pytest", "-p", "no:cacheprovider", "-q", *mode], cwd=PROJECT, env=scen.environment(log, "", SRC),
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True,
    )
    for _ in range(200):
        if up.exists():
            break
        time.sleep(0.05)
    time.sleep(0.3)
    os.killpg(process.pid, signal.SIGINT)
    out = process.communicate(timeout=40)[0]
    reported = [line for line in (log.read_text().splitlines() if log.exists() else []) if '"report"' in line]
    print(f"  [{' '.join(mode) or 'seq'}] exit {process.returncode}; reported: {reported or 'nothing'}; the last line: {out.split(chr(10))[-2].split(' in ')[0]}")
