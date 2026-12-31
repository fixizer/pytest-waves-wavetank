"""Another plugin gives pytest-xdist a scheduler of its own in a run with waves: each way to do so, and what must stay as it is.

Usage: python trials.py PYTHON SRC                  stand-ins for a plugin (standin.py), one after another in the ways of WAYS
       python trials.py PYTHON SRC OPTIONS [...]     a plugin that the environment of PYTHON has: one run for each OPTIONS, a
                                                     string such as "-n 2 --timing-cpus 2"
The project has six tests in three waves, two in each.
"""
from __future__ import annotations

import collections
import concurrent.futures
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "subwaves"))
import scen

SRC = scen.start(*sys.argv[1:3])
MODULE = "import pytest\npytestmark = pytest.mark.wave({wave!r})\ndef test_one(): pass\ndef test_two(): pass\n"
WAVES = {f"test_{wave}.py": MODULE.format(wave=wave) for wave in "abc"} | {"pyproject.toml": '[tool.pytest]\nwaves = ["a", "b", "c"]\n'}
BROKEN = WAVES | {"test_broken.py": "import nothing_of_this_name\n"}
UNDECLARED = WAVES | {"test_typo.py": 'import pytest\n@pytest.mark.wave("typo")\ndef test_x(): pass\n'}
PLAIN = {"test_p.py": "def test_one(): pass\n", "pytest.ini": "[pytest]\n"}
WAYS = [
    ("no stand-in", "", "-n 2", WAVES),
    ("a plain hook, registered in the pytest_configure of a plugin given with -p", "plain", "-n 2", WAVES),
    ("a plain hook, registered in pytest_sessionstart", "plain-start", "-n 2", WAVES),
    ("a plain hook, registered in a tryfirst pytest_configure", "plain-first", "-n 2", WAVES),
    ("a tryfirst hook", "tryfirst", "-n 2", WAVES),
    ("a trylast hook", "trylast", "-n 2", WAVES),
    ("a wrapper that gives its own", "wrapper", "-n 2", WAVES),
    ("a tryfirst wrapper that gives its own", "outer", "-n 2", WAVES),
    ("the same, registered in pytest_sessionstart, later than that of pytest-waves", "outer-start", "-n 2", WAVES),
    ("a wrapper that only looks", "look", "-n 2", WAVES),
    ("a wrapper that puts its own around and hands everything on", "around", "-n 2", WAVES),
    ("a tryfirst hook that gives none", "nothing", "-n 2", WAVES),
    ("a wrapper that puts its own around, hands the workers on and hands out the tests itself", "partly", "-n 2", WAVES),
    ("tryfirst, with -n 1", "tryfirst", "-n 1", WAVES),
    ("tryfirst, with --dist loadscope", "tryfirst", "-n 2 --dist loadscope", WAVES),
    ("tryfirst, with --no-waves", "tryfirst", "-n 2 --no-waves", WAVES),
    ("tryfirst, with --waves-plan", "tryfirst", "-n 2 --waves-plan", WAVES),
    ("tryfirst, without -n", "tryfirst", "", WAVES),
    ("tryfirst, a project without settings and markers", "tryfirst", "-n 2", PLAIN),
    ("tryfirst, a module that fails to import", "tryfirst", "-n 2", BROKEN),
    ("the same with --continue-on-collection-errors", "tryfirst", "-n 2 --continue-on-collection-errors", BROKEN),
    ("the same with -x", "tryfirst", "-n 2 -x", BROKEN),
    ("tryfirst, a marker with a wave that is not declared", "tryfirst", "-n 2", UNDECLARED),
    ("tryfirst, a worker goes down before a test list has come", "tryfirst+before", "-n 2", WAVES),
    ("tryfirst, a worker goes down after the test list of the other one has come", "tryfirst+after", "-n 2", WAVES),
    ("no stand-in, a worker goes down before a test list has come", "+before", "-n 2", WAVES),
    ("no stand-in, a worker goes down after the test list of the other one has come", "+after", "-n 2", WAVES),
]


def run(number: int, way: str, options: str, files: dict[str, str], standin: bool = True) -> str:
    project = scen.WORK / f"scheduler-{number}"
    scen.make(project, files)
    (project / "conftest.py").unlink()
    env = dict(os.environ, STANDIN=way, PYTHONPATH=f"{SRC}{os.pathsep}{HERE}", PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTEST_ADDOPTS", None)
    command = [scen.PYTHON, "-m", "pytest", "-p", "no:cacheprovider", *(["-p", "standin"] if standin else []), "-q", *options.split()]
    done = subprocess.run(command, cwd=project, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
    found = [line for line in done.stdout.splitlines() if re.match(r"ERROR|!!!|INTERNALERROR> \w*(Error|\w+\.\w*Error)\b", line) or re.search(r"\d (passed|failed|error)|no tests ran", line)]
    lines = collections.Counter(re.sub(r" in \d+\.\d+s.*|while importing test module.*|!!!!+", "", line).strip(" =") for line in found)
    return f"exit {done.returncode} | " + " | ".join(line[:330] if count == 1 else f"{line[:330]} ({count} times)" for line, count in lines.items())


runs = [(options, "", options, WAVES, False) for options in sys.argv[3:]] or [(*way, True) for way in WAYS]
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    results = [(title, pool.submit(run, number, *rest)) for number, (title, *rest) in enumerate(runs)]
    for title, result in results:
        print(f"{title}: {result.result()}")
