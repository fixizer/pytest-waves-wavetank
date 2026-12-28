# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
# h.py runs the projects; vanish.py and fake.py (with fake5.py) are 1.4 of the block, race.py, sched.py and alone.py 1.5.  f9 is there a clone of 24ee0a0
# with second.patch and third.patch, g4 one that has guard.patch as well, w24 one of 24ee0a0, and me/repl/src-v* have the source of the releases.
"""alone.py: a conftest that shuts down one worker alone while it waits with a test of a later wave; each release, the patches ("patch" is third.patch, "guard"
that and guard.patch) and no pytest-waves.  Every test of the later wave fails, so a run that passes, or that names fewer than all, has lost one."""
import sys; sys.path.insert(0, "W/me/hide/x")
import h; from h import *
R = T / "me/repl"; h.SRC |= {v: R / f"src-v{v}/src" for v in ("0.1.0", "0.2.0", "0.2.1")} | {"before": T / "w24/src", "patch": T / "f9/src", "guard": T / "g4/src"}
CONF = '''
import pathlib
nodes = []
def pytest_testnodeready(node):
    nodes.append(node)
def pytest_runtest_logreport(report):  # in the controller: once test_a runs, the worker that waits is shut down
    if hasattr(report, "node") and report.when == "setup" and report.nodeid.endswith("::test_a"):
        for node in nodes:
            if node is not report.node: node.shutdown()
def pytest_sessionfinish(session):
    if hasattr(session.config, "workerinput"): pathlib.Path(__file__).with_name("ended").touch()
'''
A = '''
import pathlib, time, pytest
@pytest.mark.wave("a")
def test_a():
    end = time.monotonic() + 10
    while not pathlib.Path(__file__).with_name("ended").exists() and time.monotonic() < end: time.sleep(0.01)
'''
B = 'import pytest\npytestmark = pytest.mark.wave("b")\ndef test_{0}(): assert False\n'
jobs = []
for count in 1, 3:
    files = {"pytest.ini": "[pytest]\nwaves = a b\n", "conftest.py": CONF, "test_a.py": A} | {f"test_b{n}.py": B.format(f"b{n}") for n in range(1, count + 1)}
    for src in "none", "0.1.0", "0.2.0", "0.2.1", "before", "patch", "guard":
        jobs.append((f"{count} tests in the later wave | {src}", dict(files=files, src=src, py="3.15", args=["-n", "2"])))
table(jobs, 4)
