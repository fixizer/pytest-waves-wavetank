# Paths of the reviewer's machine are shortened: W is the folder of this review there, REVIEWER that of all reviews.
"""names.py OUT JOBS [NAME ...]: one name of Python or pytest after the other, replaced in ten ways while a small project runs, without pytest-waves and
with it.  Run it where it can write nothing but its own folder: with some of these names replaced, pytest writes into other places (a mount namespace
whose root is read-only).  Each run has 15 seconds and 4,000,000 KB, and ends together with this script.  OUT gets a line for each run."""
import atexit, concurrent.futures as cf, os, pathlib, re, resource, signal, subprocess, sys, tempfile, threading
H = pathlib.Path(__file__).resolve().parent; B = pathlib.Path("REVIEWER"); T3 = B / "work/third"
SRC = {"none": None, "0.2.1": T3 / "me/repl/src-v0.2.1/src", "before": T3 / "w24/src", "patch": T3 / "me/run2/src"}
PYS = {"3.15": B / "side/env/bin/python", "3.11": B / "side/envs/low311/bin/python"}
NAMES = """builtins.open builtins.print builtins.input builtins.sorted builtins.__import__ builtins.id builtins.hasattr
io.open io.StringIO io.BytesIO io.TextIOWrapper io.text_encoding codecs.open codecs.lookup
os.path.join os.path.exists os.path.isfile os.path.isdir os.path.abspath os.path.basename os.path.dirname os.path.expanduser os.path.expandvars os.path.getsize os.path.getmtime os.path.normpath os.path.realpath os.path.relpath os.path.split os.path.splitext os.path.splitroot os.path.splitdrive os.path.commonpath os.path.commonprefix os.path.islink os.path.isabs os.path.samefile os.path.normcase
os.getcwd os.listdir os.scandir os.walk os.stat os.lstat os.mkdir os.makedirs os.remove os.unlink os.rename os.replace os.rmdir os.environ os.getenv os.getpid os.getppid os.system os.popen os.fspath os.open os.read os.write os.close os.name os.sep os.linesep os.kill os.chdir os.access os.urandom os.cpu_count os.get_terminal_size os.getuid os.chmod os.fsync os.fdopen os.fsencode os.fsdecode os.path os.wait os.waitpid os.pipe os.dup os.dup2 os.isatty os.strerror
pathlib.Path pathlib.PosixPath pathlib.PurePath pathlib.Path.read_text pathlib.Path.read_bytes pathlib.Path.write_text pathlib.Path.write_bytes pathlib.Path.open pathlib.Path.exists pathlib.Path.is_file pathlib.Path.is_dir pathlib.Path.mkdir pathlib.Path.resolve pathlib.Path.stat pathlib.Path.lstat pathlib.Path.glob pathlib.Path.rglob pathlib.Path.iterdir pathlib.Path.unlink pathlib.Path.touch pathlib.Path.rename pathlib.Path.replace pathlib.Path.home pathlib.Path.cwd pathlib.Path.expanduser pathlib.Path.absolute pathlib.Path.rmdir pathlib.Path.chmod pathlib.Path.samefile pathlib.Path.is_symlink
pathlib.PurePath.joinpath pathlib.PurePath.with_name pathlib.PurePath.with_suffix pathlib.PurePath.relative_to pathlib.PurePath.is_relative_to pathlib.PurePath.as_posix pathlib.PurePath.parent pathlib.PurePath.name pathlib.PurePath.stem pathlib.PurePath.suffix pathlib.PurePath.parts pathlib.PurePath.match
json.load json.loads json.dump json.dumps json.JSONDecoder json.JSONEncoder json.decoder.JSONDecoder.decode json.JSONDecoder.raw_decode json.JSONEncoder.encode json.JSONEncoder.default json.detect_encoding
time.time time.sleep time.monotonic time.perf_counter time.strftime time.localtime time.gmtime time.time_ns datetime.datetime datetime.date random.random random.randint random.choice random.seed random.shuffle random.sample random.Random
shutil.rmtree shutil.copy shutil.copyfile shutil.copytree shutil.move shutil.which shutil.disk_usage shutil.get_terminal_size tempfile.mkdtemp tempfile.mkstemp tempfile.NamedTemporaryFile tempfile.TemporaryDirectory tempfile.gettempdir tempfile.TemporaryFile
subprocess.run subprocess.Popen subprocess.check_output subprocess.check_call subprocess.call socket.socket socket.create_connection socket.gethostname socket.getaddrinfo uuid.uuid4 uuid.uuid1 sys.exit sys.argv sys.platform sys.stdout sys.stderr sys.stdin sys.path sys.modules sys.version_info sys.exc_info sys.getsizeof sys.executable
logging.getLogger logging.info logging.basicConfig threading.Thread threading.Lock multiprocessing.Process copy.deepcopy copy.copy re.match re.search re.split re.sub re.compile re.findall re.fullmatch difflib.unified_diff inspect.getsource inspect.signature inspect.stack importlib.import_module importlib.reload importlib.metadata.version functools.partial functools.wraps functools.reduce collections.Counter collections.OrderedDict collections.namedtuple collections.defaultdict itertools.chain contextlib.suppress getpass.getuser getpass.getpass platform.system platform.node signal.signal warnings.warn traceback.format_exc traceback.print_exc types.SimpleNamespace gc.collect glob.glob hashlib.sha256 hashlib.md5 base64.b64encode pickle.dumps pickle.loads pickle.load csv.reader textwrap.dedent enum.Enum string.Template locale.getlocale locale.setlocale
pytest.skip pytest.fail pytest.exit pytest.xfail pytest.raises pytest.warns pytest.importorskip pytest.approx pytest.mark pytest.param pytest.fixture pytest.hookimpl pytest.main pytest.UsageError pytest.ExceptionInfo pytest.TestReport pytest.CollectReport pytest.CallInfo pytest.StashKey pytest.Item pytest.File pytest.Session pytest.Collector pytest.Directory pytest.Dir pytest.Module pytest.Class pytest.Function pytest.Package pytest.Config pytest.Mark
_pytest.outcomes.skip _pytest.outcomes.fail _pytest.outcomes.Skipped _pytest.outcomes.Failed _pytest.outcomes.exit _pytest.outcomes.Exit _pytest.outcomes.XFailed _pytest.runner.collect_one_node""".split()
KIND = """
import sys
from unittest import mock
import pytest
name = {name!r}
def new():
    "A mock; for what is no function, a value of its kind."
    return {{"os.name": "nt", "os.sep": "\\\\", "os.linesep": "\\r\\n", "sys.platform": "win32", "sys.executable": "/no/python"}}.get(name)
def patch():
    if name in ("os.environ", "sys.modules"): return mock.patch.dict(name, {{"SOMETHING": "1"}} if name == "os.environ" else {{"requests": mock.MagicMock()}}, clear=name == "os.environ")
    if name == "sys.argv": return mock.patch(name, ["prog", "-x"])
    if name == "sys.path": return mock.patch(name, [])
    if name == "sys.version_info": return mock.patch(name, (2, 7, 0))
    if name in ("sys.stdout", "sys.stderr", "sys.stdin"): return mock.patch(name)
    value = new()
    return mock.patch(name) if value is None else mock.patch(name, value)
"""
FIX = KIND + """
import os

@pytest.fixture(scope="module", autouse=True)
def replaced():
    with patch(): yield
"""
CONF = KIND + "\npatcher = patch()\npatcher.start()\n"
UNTIL = {  # replaced for a while: from where, and until where
    "import-sessionstart": KIND + "\npatcher = patch()\npatcher.start()\n\ndef pytest_sessionstart():\n    patcher.stop()\n",
    "import-configure": KIND + "\npatcher = patch()\npatcher.start()\n\n@pytest.hookimpl(trylast=True)\ndef pytest_configure():\n    patcher.stop()\n",
    "configure-sessionstart": KIND + "\npatcher = patch()\n\ndef pytest_configure():\n    patcher.start()\n\ndef pytest_sessionstart():\n    patcher.stop()\n",
    "configure-collected": KIND + "\npatcher = patch()\n\ndef pytest_configure():\n    patcher.start()\n\n@pytest.hookimpl(trylast=True)\ndef pytest_collection_finish():\n    patcher.stop()\n",
    "sessionstart-collected": KIND + "\npatcher = patch()\n\n@pytest.hookimpl(trylast=True)\ndef pytest_sessionstart():\n    patcher.start()\n\n@pytest.hookimpl(trylast=True)\ndef pytest_collection_finish():\n    patcher.stop()\n",
    "collected-runloop": KIND + "\npatcher = patch()\n\n@pytest.hookimpl(tryfirst=True)\ndef pytest_collection_finish():\n    patcher.start()\n\n@pytest.hookimpl(tryfirst=True)\ndef pytest_runtestloop():\n    patcher.stop()\n",
    "runloop": KIND + "\npatcher = patch()\n\n@pytest.hookimpl(tryfirst=True)\ndef pytest_runtestloop():\n    patcher.start()\n\n@pytest.hookimpl(tryfirst=True)\ndef pytest_sessionfinish():\n    patcher.stop()\n",
}
FILES = {
    "fails": {"pytest.ini": "[pytest]\nwaves = one two three\n",
        "test_a.py": "import pytest\npytestmark = pytest.mark.wave('one')\ndef test_1(): pass\ndef test_2(): pass\n",
        "test_b.py": "import pytest\npytestmark = [pytest.mark.wave('two'), pytest.mark.wave_group('g', stop_on_failure=True)]\ndef test_3(): assert False\ndef test_4(): pass\n",
        "test_c.py": "import pytest\npytestmark = pytest.mark.wave('three')\ndef test_5(): pass\n"},
    "passes": {"pytest.ini": "[pytest]\nwaves = one two three\n",
        "test_a.py": "import pytest\npytestmark = pytest.mark.wave('one')\ndef test_1(): pass\ndef test_2(): pass\n",
        "test_b.py": "import pytest\npytestmark = [pytest.mark.wave('two'), pytest.mark.wave_group('g', stop_on_failure=True)]\ndef test_3(): pass\ndef test_4(): pass\n",
        "test_c.py": "import pytest\npytestmark = pytest.mark.wave('three')\ndef test_5(): pass\n"},
}


KB = 4_000_000; SECONDS = 60; _live = set(); _lock = threading.Lock()
def _limit():
    os.setsid(); resource.setrlimit(resource.RLIMIT_AS, (KB * 1024, KB * 1024)); resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
def _end(pid):
    try: os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError): pass
def run(cmd, cwd=None, env=None, seconds=SECONDS):
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", preexec_fn=_limit)
    with _lock: _live.add(p.pid)
    late = False
    try:
        try: out, err = p.communicate(timeout=seconds)
        except subprocess.TimeoutExpired: late = True; _end(p.pid); out, err = p.communicate()
    finally:
        _end(p.pid)   # what the run left behind: its workers are in its session
        with _lock: _live.discard(p.pid)
    return subprocess.CompletedProcess(cmd, "TIMEOUT" if late else p.returncode, out, err)
def _all(*_):
    for pid in list(_live): _end(pid)
atexit.register(_all)
if threading.current_thread() is threading.main_thread():
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP): signal.signal(s, lambda *_: (_all(), os._exit(143)))


def one(how, env, kind, name, n, version):
    with tempfile.TemporaryDirectory(dir=H / "tmp") as top:
        top = pathlib.Path(top); (top / "p").mkdir(); (top / "t").mkdir()
        for f, text in FILES[kind].items(): (top / "p" / f).write_text(text)
        conf = {"fixture": FIX, "conftest": CONF, "module": "", **UNTIL}[how]
        if conf: (top / "p/conftest.py").write_text(conf.format(name=name))
        if how == "module":
            (top / "p/test_0.py").write_text((KIND + "\npytestmark = pytest.mark.wave('one')\npatcher = patch()\npatcher.start()\ndef test_0(): pass\n").format(name=name))
        e = {**os.environ, "TMPDIR": str(top / "t"), "PYTHONDONTWRITEBYTECODE": "1"}; e.pop("PYTHONPATH", None)
        more = ["-p", "no:waves"]
        if SRC[version]: e["PYTHONPATH"] = str(SRC[version]); more = []
        if n: more += ["-n", str(n)]
        r = run(["nice", "-n", "10", str(PYS[env]), "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rA", "--tb=short", *more],
                       cwd=top / "p", env=e, seconds=15)
        if r.returncode == "TIMEOUT": return "TIMEOUT", "", ""
        out = r.stdout + r.stderr
        last = [l for l in out.splitlines() if re.search(r"\b(passed|failed|errors?|skipped|no tests ran)\b.* in ", l)]
        why = [l for l in out.splitlines() if re.match(r"INTERNALERROR> [\w.]*(Error|Exception|Exit)", l) or l.startswith(("ERROR:", "E   "))]
        return r.returncode, re.sub(r" in [\d.]+s.*", "", last[-1].strip("= ")) if last else "", (why[-1][:150] if why else "")


def good(how, kind, version, r):
    x = 1 if how == "module" else 0
    want = {("fails", "none"): (1, f"1 failed, {4+x} passed"), ("fails", "w"): (1, f"1 failed, {2+x} passed, 2 skipped"),
            ("passes", "none"): (0, f"{5+x} passed"), ("passes", "w"): (0, f"{5+x} passed")}
    return (r[0], re.sub(r", \d+ warnings?", "", r[1])) == want[(kind, "none" if version == "none" else "w")]


def row(job):
    how, env, name, kind, n = job
    first = one(how, env, kind, name, n, "none")
    if not good(how, kind, "none", first): return job, "PYTEST ITSELF", f"none: {first}"
    patch = one(how, env, kind, name, n, "patch")
    if good(how, kind, "patch", patch): return job, "as it should be", ""
    rest = {v: one(how, env, kind, name, n, v) for v in ("before", "0.2.1")}
    return job, "WAVES", "\t".join(f"{v}: {'ok' if good(how, kind, v, r) else r}" for v, r in {"patch": patch, "none": first, **rest}.items())


def main():
    out, jobs, *names = sys.argv[1:]
    hows = ["fixture", "module", "conftest", *UNTIL]
    todo = [(h, e, name, kind, n) for name in names or NAMES for h in hows for e in PYS for kind, n in (("fails", 0), ("fails", 1), ("passes", 1))]
    (H / "tmp").mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(int(jobs)) as pool, open(out, "w") as file:
        for job, what, more in pool.map(row, todo):
            print(*job, what, *([more] if more else []), sep="\t", file=file, flush=True)


if __name__ == "__main__":
    main()
