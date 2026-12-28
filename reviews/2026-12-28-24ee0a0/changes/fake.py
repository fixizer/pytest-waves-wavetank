# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
# h.py runs the projects; vanish.py and fake.py (with fake5.py) are 1.4 of the block, race.py, sched.py and alone.py 1.5.  f9 is there a clone of 24ee0a0
# with second.patch and third.patch, g4 one that has guard.patch as well, w24 one of 24ee0a0, and me/repl/src-v* have the source of the releases.
"""pyfakefs started by hand by a fixture of a module, with and without its pytest plugin; the last test of the first wave fails."""
import sys; sys.path.insert(0, "W/me/hide/x")
from h import *; from h import _limit
PY["3.11"] = T / "fakefs/v311/bin/python"; PY["3.15"] = T / "fakefs/v315/bin/python"
A = """import os, pytest
from pyfakefs.fake_filesystem_unittest import Patcher
pytestmark = pytest.mark.wave("setup")

@pytest.fixture(scope="module", autouse=True)
def files():
    with Patcher() as patcher:
        patcher.fs.create_file("/data/one.txt", contents="1")
        yield

def test_1(): assert open("/data/one.txt").read() == "1"
def test_2(): assert not os.path.exists("/data/one.txt"), "this test fails"
"""
B = 'import pytest\n@pytest.mark.wave("main")\ndef test_3(): pass\n'
FILES = {"pytest.ini": "[pytest]\nwaves = setup main\nmarkers =\n    wave\n", "test_a.py": A, "test_b.py": B}
jobs = []
for what, plugin in {"without the plugin of pyfakefs": [], "with it": ["-p", "pyfakefs.pytest_plugin"]}.items():
    for py in ("3.11", "3.15"):
        for n in ([], ["-n", "1"], ["-n", "2"]):
            for src in ("none", "0.2.1", "f9") + tuple(sys.argv[1:]):
                waves = [] if src == "none" else ["-p", "pytest_waves.plugin"]
                jobs.append((f"{what} | {py} | {' '.join(n) or '-n 0'} | {src.split('/')[-2] if '/' in src else src}", dict(files=FILES, src=src, py=py, args=["-p", "xdist", "-p", "xdist.looponfail", *waves, *plugin, *n], env={"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"})))
table(jobs)
