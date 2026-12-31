"""Late reports of point 25, from a plugin of the process that runs the tests or of the controller.

late.py WORK TIMES py:PYTHON=NAME ... src:SRC=NAME ...: WORK is a directory that is made anew, PYTHON an interpreter with pytest and pytest-xdist,
SRC the directory src with the prototype and point25.patch, TIMES how often each parallel run is made.
"""
import collections, concurrent.futures, os, pathlib, re, shutil, subprocess, sys
work = pathlib.Path(sys.argv[1]).resolve(); shutil.rmtree(work, ignore_errors=True); times = int(sys.argv[2])
pys = [a[3:].split("=") for a in sys.argv[3:] if a.startswith("py:")]
srcs = [a[4:].split("=") for a in sys.argv[3:] if a.startswith("src:")]
WAVES = '[pytest]\nwaves = ["install", "web/{login, pages, logout}", "cleanup", "last"]\n'
TEST = '''
import os, pytest
FAIL = os.environ.get("FAILS", "")
@pytest.mark.wave("install")
def test_install(): pass
@pytest.mark.wave("web/login")
def test_login(): assert FAIL != "login"
@pytest.mark.wave("web/pages")
def test_pages(): pass
@pytest.mark.wave("web/pages")
@pytest.mark.wave_group("other")
def test_pages2(): pass
@pytest.mark.wave("web/logout")
def test_logout(): pass
@pytest.mark.wave("cleanup")
def test_cleanup(): pass
@pytest.mark.wave("last")
def test_last(): pass
'''
CONF = '''
import os, pytest
WHAT, WHEN = os.environ["WHAT"], os.environ["WHEN"]        # rerun/failed; logstart/setup
def pytest_configure(config):
    if not hasattr(config, "workerinput"):
        config.pluginmanager.register(Late(config), "late")
class Late:
    def __init__(self, config):
        self.config, self.done, self.seen = config, False, []
    def log(self):
        if self.done: return
        self.done = True
        report = pytest.TestReport("test_m.py::test_login", ("test_m.py", 5, "test_login"), {}, WHAT, "late" if WHAT == "failed" else None, "call")
        self.config.hook.pytest_runtest_logreport(report=report)
    def pytest_runtest_logstart(self, nodeid, location):
        if WHEN == "logstart" and "test_pages" in nodeid: self.log()
    @pytest.hookimpl(trylast=True)
    def pytest_runtest_logreport(self, report):
        name = report.nodeid.split("::")[1][5:]
        waves = getattr(report, "waves", None)
        skip = waves["skip"]["cause"]["wave"] if waves and waves["skip"] else None
        if report.when == "call" and not report.skipped or report.when == "setup" and report.skipped or report.failed:
            self.seen.append(f"{name}={report.outcome}" + (f"<{skip}>" if skip else ""))
        if WHEN == "setup" and "test_pages" in report.nodeid and report.when == "setup": self.log()
    def pytest_sessionfinish(self):
        with open(os.environ["SEEN"], "w") as f: f.write(" ".join(self.seen))
'''
def run(job):
    (py, name), (src, s), what, when, mode, n = job
    d = work / re.sub(r"\W+", "_", f"{name}-{s}-{what}-{when}-{mode}-{n}"); (d / "p").mkdir(parents=True); (d / "t").mkdir()
    for f, t in {"pytest.toml": WAVES, "test_m.py": TEST, "conftest.py": CONF}.items(): (d / "p" / f).write_text(t)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST")}
    env.update(PYTHONPATH=os.path.abspath(src), PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(d / "t"), SEEN=str(d / "seen"), WHAT=what, WHEN=when, FAILS="login" if what == "rerun" else "")
    r = subprocess.run([py, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--color=no", *mode.split()], cwd=d / "p", env=env, capture_output=True, text=True, timeout=60)
    seen = (d / "seen").read_text().split() if (d / "seen").exists() else [r.stdout[-300:]]
    # the two groups of web/pages run at the same time: sort what is of one subwave
    order = ["install", "login", "pages", "pages2", "logout", "cleanup", "last"]
    seen = sorted(seen, key=lambda x: order.index(re.match(r"\w+", x)[0]))
    return f"exit {r.returncode} " + " ".join(seen)
jobs = [(tuple(p), tuple(s), what, when, mode, n) for p in pys for s in srcs for what in ("rerun", "failed") for when in ("setup", "logstart") for mode in ("", "-n2", "-n4") for n in range(times if mode else 1)]
with concurrent.futures.ThreadPoolExecutor(3) as pool: got = dict(zip(jobs, pool.map(run, jobs)))
for what in ("rerun", "failed"):
    for when in ("setup", "logstart"):
        print(f"== {'test_login fails, taken back' if what == 'rerun' else 'test_login passes, a failure of it comes'} at the {'setup report' if when == 'setup' else 'start'} of the first test of web/pages")
        for s in srcs:
            for mode in ("", "-n2", "-n4"):
                c = collections.Counter()
                for p in pys:
                    for n in range(times if mode else 1): c[got[tuple(p), tuple(s), what, when, mode, n]] += 1
                for k, v in c.items(): print(f"   {s[1]:9} {mode or 'one':4} {v:3}x {k}")
