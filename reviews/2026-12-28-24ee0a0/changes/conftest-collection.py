# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
"""coll.py: something replaced in the workers while they collect, or in the controller at the same time; the wave that runs last comes first by name, and needs the first one"""
import os, pathlib, re, subprocess, sys, tempfile
T3 = pathlib.Path("W"); S = pathlib.Path("REVIEWER/side")
PY = {"3.15": S / "env/bin/python", "3.11": S / "envs/low311/bin/python"}
SRC = {"none": None, "0.2.1": T3 / "me/repl/src-v0.2.1/src", "24ee0a0": T3 / "w24/src", **{a.split("=")[0]: pathlib.Path(a.split("=")[1]) for a in sys.argv[1:]}}
WHAT = {"os.path.join -> ntpath": 'mock.patch("os.path.join", ntpath.join)', "posixpath.join -> ntpath": 'mock.patch("posixpath.join", ntpath.join)', "os.name": 'mock.patch("os.name", "nt")',
        "os.replace": 'mock.patch("os.replace")', "Path.write_text": 'mock.patch("pathlib.Path.write_text")', "PurePath.with_name": 'mock.patch("pathlib.PurePath.with_name")', "json.dumps": 'mock.patch("json.dumps", return_value="null")'}
A = "import pathlib, time, pytest\npytestmark = pytest.mark.wave('last')\ndef test_1(): assert pathlib.Path('ready').exists()\n"
B = "import pathlib, time, pytest\npytestmark = pytest.mark.wave('first')\ndef test_2():\n    time.sleep(0.3); pathlib.Path('ready').touch()\n"
CONF = """
import ntpath, pytest
from unittest import mock
patch = {what}
@pytest.hookimpl(trylast=True)
def pytest_sessionstart(session):
    if {where}: patch.start()
@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    patch.stop()
"""
for name, what in WHAT.items():
        for v, py in PY.items():
            row = []
            for s, src in SRC.items():
                with tempfile.TemporaryDirectory(dir=T3 / "me/early/loop") as d:
                    d = pathlib.Path(d); (d / "t").mkdir(); (d / "p").mkdir()
                    (d / "p/pytest.ini").write_text("[pytest]\nwaves = first last\n"); (d / "p/test_a.py").write_text(A); (d / "p/test_b.py").write_text(B)
                    (d / "p/conftest.py").write_text(CONF.format(what=what, where='hasattr(session.config, "workerinput")'))
                    env = {k: x for k, x in os.environ.items() if not k.startswith("PYTEST")} | {"PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(d / "t")}
                    more = ["-p", "no:waves"] if src is None else []
                    if src: env["PYTHONPATH"] = str(src)
                    try: r = subprocess.run([str(py), "-m", "pytest", "-p", "no:cacheprovider", "-q", "-n", "2", *more], cwd=d / "p", env=env, capture_output=True, text=True, timeout=60)
                    except subprocess.TimeoutExpired: row.append(f"{s}: TIMEOUT"); continue
                    last = [l for l in (r.stdout + r.stderr).splitlines() if re.search(r"(passed|failed|error|no tests ran).* in ", l)]
                    row.append(f"{s}: {r.returncode} {re.sub(' in .*', '', last[-1].strip('= ')) if last else '?'} left {sorted(p.name for p in (d / 't').iterdir())[:2]}")
            print(f"{name:24} {v}  " + " | ".join(row), flush=True)
