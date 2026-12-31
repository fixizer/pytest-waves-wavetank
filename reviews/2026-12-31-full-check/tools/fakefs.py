"""pyfakefs started by hand by a fixture of a module, without its pytest plugin: with pytest alone, with 0.2.1 and with the code of 0.3.0."""
# REVIEWER stands for the folder of the reviewer on that machine.
import concurrent.futures as cf, os, pathlib, re, resource, shutil, signal, subprocess, sys, tempfile
S = pathlib.Path(__file__).resolve().parent
R = pathlib.Path("REVIEWER")
PY = {"3.15": R / "side/env/bin/python", "3.11": R / "side/envs/low311/bin/python"}
SRC = {"pytest alone": None, "0.2.1": R / "work/fifth/v021/src", "92abc7f": R / "work/fifth/rev/src"}
A = """import os, pytest
from pyfakefs.fake_filesystem_unittest import Patcher
pytestmark = pytest.mark.wave("setup")

@pytest.fixture(scope="module", autouse=True)
def files():
    with Patcher() as patcher:
        patcher.fs.add_real_directory(os.path.dirname(__file__))
        patcher.fs.create_file("/data/one.txt", contents="1")
        yield

def test_1(): assert open("/data/one.txt").read() == "1"
def test_2(): assert not os.path.exists("/data/one.txt"), "this test fails"
"""
FILES = {"pytest.ini": "[pytest]\nwaves = setup main\nmarkers =\n    wave\n", "test_a.py": A, "test_b.py": 'import pytest\n@pytest.mark.wave("main")\ndef test_3(): pass\n'}
def limit():
    os.setsid(); resource.setrlimit(resource.RLIMIT_AS, (4_000_000_000,) * 2); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
def run(job):
    py, n, src, capture = job
    top = pathlib.Path(tempfile.mkdtemp(dir=S, prefix="r-"))
    (top / "p").mkdir(); (top / "t").mkdir()
    for f, text in FILES.items(): (top / "p" / f).write_text(text)
    paths = [str(S / "lib")] + ([str(SRC[src])] if SRC[src] else [])
    e = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "PYTHON"))} | {"PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(top / "t"), "PYTHONPATH": ":".join(paths), "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    waves = ["-p", "pytest_waves.plugin"] if SRC[src] else ["-p", "no:waves"]
    p = subprocess.Popen(["taskset", "-c", "0-15", str(PY[py]), "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rA", "--tb=short", "-p", "xdist", "-p", "xdist.looponfail", *waves, *capture, *n], cwd=top / "p", env=e, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="surrogateescape", preexec_fn=limit)
    try: out, _ = p.communicate(timeout=40); code = p.returncode
    except subprocess.TimeoutExpired: code = "HANGS (40 s)"; os.killpg(p.pid, signal.SIGKILL); out, _ = p.communicate()
    try: os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError: pass
    last = [l for l in out.splitlines() if re.search(r"\b(passed|failed|errors?|skipped|no tests ran)\b.* in ", l)]
    why = [l for l in out.splitlines() if re.match(r"INTERNALERROR> [\w.]*(Error|Exception|Exit)", l) or l.startswith("ERROR")]
    shutil.rmtree(top, ignore_errors=True)
    return f"{py} {' '.join(n) or 'one process':12} {' '.join(capture) or 'usual capture':14} {src:13} exit {code}  {last[-1].strip('= ') if last else '?'}  {why[-1][:150] if why else ''}"
jobs = [(py, n, src, c) for py in PY for c in ([], ["-s"]) for n in ([], ["-n", "1"], ["-n", "2"]) for src in SRC]
with cf.ThreadPoolExecutor(6) as pool:
    for line in pool.map(run, jobs): print(line, flush=True)
