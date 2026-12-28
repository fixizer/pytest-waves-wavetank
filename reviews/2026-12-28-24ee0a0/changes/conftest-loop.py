# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
"""loop.py: something replaced in the controller alone, or in each process, while the tests run; the last test fails.  The number of workers is the N of the environment, 1 where it has none."""
import os, pathlib, re, subprocess, sys, tempfile
T3 = pathlib.Path("W"); S = pathlib.Path("REVIEWER/side")
PY = {"3.15": S / "env/bin/python", "3.11": S / "envs/low311/bin/python"}
SRC = {"none": None, "0.2.1": T3 / "me/repl/src-v0.2.1/src", "24ee0a0": T3 / "w24/src", **{a.split("=")[0]: pathlib.Path(a.split("=")[1]) for a in sys.argv[1:]}}
WHAT = {"os.path.join -> ntpath": 'mock.patch("os.path.join", ntpath.join)', "os.path.join mock": 'mock.patch("os.path.join")', "os.name": 'mock.patch("os.name", "nt")',
        "os.replace": 'mock.patch("os.replace")', "Path.write_text": 'mock.patch("pathlib.Path.write_text")', "PurePath.with_name": 'mock.patch("pathlib.PurePath.with_name")',
        "open": 'mock.patch("builtins.open")', "io.open": 'mock.patch("io.open")', "os.sep": 'mock.patch("os.sep", "\\\\")', "Path.replace": 'mock.patch("pathlib.Path.replace")'}
A = "import pytest\npytestmark = pytest.mark.wave('a')\ndef test_1(): pass\n"
B = "import pytest\npytestmark = pytest.mark.wave('b')\ndef test_2(): assert False\n"
CONF = """
import ntpath, pytest
from unittest import mock
patch = {what}
@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    if {where}: patch.start()
@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish(session):
    if {where}: patch.stop()
"""
for name, what in WHAT.items():
    for where in 'not hasattr(session.config, "workerinput")', "True":
        for v, py in PY.items():
            row = []
            for s, src in SRC.items():
                with tempfile.TemporaryDirectory(dir=T3 / "me/early/loop") as d:
                    d = pathlib.Path(d); (d / "t").mkdir(); (d / "p").mkdir()
                    (d / "p/pytest.ini").write_text("[pytest]\nwaves = a b\n"); (d / "p/test_a.py").write_text(A); (d / "p/test_b.py").write_text(B)
                    (d / "p/conftest.py").write_text(CONF.format(what=what, where=where))
                    env = {k: x for k, x in os.environ.items() if not k.startswith("PYTEST")} | {"PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(d / "t")}
                    more = ["-p", "no:waves"] if src is None else []
                    if src: env["PYTHONPATH"] = str(src)
                    try: r = subprocess.run([str(py), "-m", "pytest", "-p", "no:cacheprovider", "-q", "-n", os.environ.get("N", "1"), *more], cwd=d / "p", env=env, capture_output=True, text=True, timeout=60)
                    except subprocess.TimeoutExpired: row.append(f"{s}: TIMEOUT"); continue
                    last = [l for l in (r.stdout + r.stderr).splitlines() if re.search(r"(passed|failed|error|no tests ran).* in ", l)]
                    row.append(f"{s}: {r.returncode} {re.sub(' in .*', '', last[-1].strip('= ')) if last else '?'}")
            print(f"{name:24} {'controller' if where != 'True' else 'each':10} {v}  " + " | ".join(row), flush=True)
