"""KeyboardInterrupt while the workers collect, at three moments, with and without a scheduler asked first: SRC_030 SRC_PROTO WORK PYTHON=NAME ..."""
import concurrent.futures, os, pathlib, re, shutil, subprocess, sys
src = {"0.3.0": os.path.abspath(sys.argv[1]), "both": os.path.abspath(sys.argv[2])}
work = pathlib.Path(sys.argv[3]).resolve(); shutil.rmtree(work, ignore_errors=True)
pys = [a.split("=") for a in sys.argv[4:]]
INI = '[pytest]\nwaves = ["one", "two"]\nwaves_default = "two"\n'
RAN = "import os, pytest\ndef ran(n):\n    with open(os.environ['RAN'], 'a') as f: f.write(n + ' ')\n"
T = {"test_a.py": RAN + "pytestmark = pytest.mark.wave('one')\ndef test_a1(): ran('a1')\nclass TestC:\n    def test_a2(self): ran('a2')\nclass TestD:\n    def test_a3(self): ran('a3')\n",
     "test_b.py": RAN + "def test_b1(): ran('b1')\ndef test_b2(): ran('b2')\n"}
FIRST = "import pytest\nfrom xdist.scheduler import LoadScheduling\nclass Own(LoadScheduling): pass\n@pytest.hookimpl(tryfirst=True)\ndef pytest_xdist_make_scheduler(config, log): return Own(config, log)\n"
# the stand-in of tests/test_whole.py, as it stands there
CTRL_C = '''
import pathlib

FIRED = []


def pytest_collectstart(collector):
    if collector.name == "TestC" and not FIRED:
        FIRED.append(collector.nodeid)
        pathlib.Path(__file__).with_name("interrupted").touch()
        raise KeyboardInterrupt
'''
ITEMS = "def pytest_collection_modifyitems(config):\n    if hasattr(config, 'workerinput'): raise KeyboardInterrupt\n"
COLLECTION = "def pytest_collection(session):\n    if hasattr(session.config, 'workerinput'): raise KeyboardInterrupt\n"
CASES = {
  "CTRL_C of the tests": CTRL_C, "in pytest_collection_modifyitems": ITEMS, "in pytest_collection": COLLECTION,
}
def run(job):
    case, other, s, (py, name) = job
    d = work / re.sub(r"\W+", "_", f"{case}-{other}-{s}-{name}"); (d / "p").mkdir(parents=True); (d / "t").mkdir()
    for n, t in {"pytest.toml": INI, "conftest.py": (FIRST if other else "") + CASES[case], **T}.items(): (d / "p" / n).write_text(t)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST")}
    env.update(PYTHONPATH=src[s], PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(d / "t"), RAN=str(d / "ran"))
    try:
        p = subprocess.run([py, "-m", "pytest", "-p", "no:cacheprovider", "--color=no", "-ra", "-n2"], cwd=d / "p", env=env, capture_output=True, text=True, timeout=60)
        code, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as e: code, out = "hangs", (e.stdout or b"").decode()
    (d / "out").write_text(out)
    lines = [l for l in out.replace(str(d / "p"), "PROJECT").splitlines() if l.strip()]
    tell = [l for l in lines if re.search(r"way of its own|^ERROR: |INTERNALERROR> \w+(Error|Interrupt)|KeyboardInterrupt", l)]
    ran = (d / "ran").read_text().split() if (d / "ran").exists() else []
    return f"exit {code}  ran {len(ran)}  {re.sub(r' in [0-9.]+s', '', lines[-1]).strip('= ') if lines else ''} | " + " / ".join(dict.fromkeys(t[:200] for t in tell[:2]))
jobs = [(c, o, s, tuple(p)) for c in CASES for o in (True, False) for s in src for p in pys]
with concurrent.futures.ThreadPoolExecutor(3) as pool: got = dict(zip(jobs, pool.map(run, jobs)))
for c in CASES:
    for o in (True, False):
        print(f"== {c}, {'a scheduler asked first' if o else 'no other scheduler'}")
        for s in src:
            rows = {}
            for p in pys: rows.setdefault(got[c, o, s, tuple(p)], []).append(p[1])
            for r, w in rows.items(): print(f"   {s:6} {','.join(w):26} {r}")
