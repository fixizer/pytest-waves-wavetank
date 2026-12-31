"""The reviewer's own runs of what the reader of the subwave documents reported (../readers/subs.md): findings 2, 3, 6, 9, 11d and 12.

check.py SRC_030 SRC_PROTOTYPE LATEST LOWEST
SRC_PROTOTYPE is the code of 0.3.0 with subwaves/prototype.patch of ../../2026-12-31-0.4.0-trials; LATEST and LOWEST are the interpreters of an environment
with the latest and with the lowest versions.  The projects go to tmp/ beside this file.  The prototype is not right in every point: check.txt shows what it
does, and open item 30 says what the code has to do."""
import json, os, shutil, subprocess, sys, textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD, SUB = (Path(arg).resolve() for arg in sys.argv[1:3])
PY = dict(zip(("new", "low"), sys.argv[3:5]))
SHOW = '''
import os, pytest
def pytest_runtest_logreport(report):
    if os.environ.get("PYTEST_XDIST_WORKER"): return
    w = getattr(report, "waves", None)
    if report.when == "call" or report.skipped or (report.failed and report.when != "call"):
        with open(os.environ["OUT"], "a") as f:
            cause = w["skip"]["cause"]["wave"] if w and w["skip"] else None
            f.write(f"{report.nodeid.split('::')[-1]}={report.outcome}" + (f"<{cause}>" if cause else "") + " ")
'''
count = 0
def go(title, files, *args, src=SUB, env="new", modes=("", "-n2"), **variables):
    global count
    count += 1
    d = HERE / "tmp" / f"p{count}"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for name, text in files.items(): (d / name).write_text(textwrap.dedent(text).lstrip("\n"))
    (d / "show.py").write_text(SHOW)
    print(f"## {title}")
    for mode in modes:
        out = d / f"out{mode}"
        e = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST") and k != "CI"}
        e.update(PYTHONPATH=f"{src}:{d}", PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(HERE / "tmp"), OUT=str(out), **variables)
        r = subprocess.run([PY[env], "-m", "pytest", "-p", "no:cacheprovider", "-p", "show", "-q", *([mode] if mode else []), *args], cwd=d, env=e, capture_output=True, text=True, timeout=90)
        text = out.read_text() if out.exists() else ""
        said = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(("ERROR", "INTERNALERROR> ")) and ("rror:" in l or l.startswith("ERROR"))]
        print(f"   {mode or 'one process':12} exit {r.returncode}  {text}" + ("  | " + said[-1][:330] if said else ""))
    return d

T = "[tool.pytest]\n"
LIST = 'waves = ["install", "web/{login, pages, logout}", "cleanup", "last"]\nwaves_default = "install"\n'
TESTS = '''
import os, pytest
W = pytest.mark.wave
def check(name): assert name not in os.environ.get("FAIL", "").split(",")
@W("install")
def test_i(): check("i")
@W("web/login")
def test_l(): check("l")
@W("web/pages")
def test_p(): check("p")
@W("web/logout")
def test_o(): check("o")
@W("cleanup")
def test_c(): check("c")
@W("last")
def test_z(): check("z")
'''
both = {"test_m.py": TESTS}
print("=== finding 2: the cause")
go("install fails", {"pyproject.toml": T + LIST, **both}, FAIL="i")
go("continue web/login, login and pages fail", {"pyproject.toml": T + LIST + 'waves_continue_on_failure = ["web/login"]\n', **both}, FAIL="l,p")
go("continue web, login and cleanup fail", {"pyproject.toml": T + LIST + 'waves_continue_on_failure = ["web"]\n', **both}, FAIL="l,c")

print("=== finding 3: one file after the other")
BYFILE = '''
import pytest
@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop(session):
    for name in ("test_a.py", "test_b.py"):
        session.items = []
        session.perform_collect([name])
        for i, item in enumerate(session.items):
            session.config.hook.pytest_runtest_protocol(item=item, nextitem=session.items[i + 1] if i + 1 < len(session.items) else None)
    return True
'''
def part(n): return f'''
import os, pytest
W = pytest.mark.wave
def check(name): assert name not in os.environ.get("FAIL", "").split(",")
@W("web/login")
def test_l{n}(): check("l{n}")
@W("web/pages")
def test_p{n}(): check("p{n}")
@W("cleanup")
def test_c{n}(): check("c{n}")
'''
two = {"pyproject.toml": T + LIST, "test_a.py": part(1), "test_b.py": part(2)}
go("one run, login of the second file fails", two, FAIL="l2")
go("file after file, the same", {**two, "conftest.py": BYFILE}, modes=("",), FAIL="l2")
go("file after file, login of the first file fails", {**two, "conftest.py": BYFILE}, modes=("",), FAIL="l1")

print("=== finding 6: a plugin of the controller takes a failure back, or reports one, when another test begins")
CTRL = '''
import copy, os
def pytest_configure(config):
    if not hasattr(config, "workerinput"): config.pluginmanager.register(Late(config), "late")
class Late:
    def __init__(self, config): self.config, self.kept, self.busy = config, {}, False
    def pytest_runtest_logreport(self, report):
        if self.busy: return
        name = report.nodeid.split("::")[-1]
        if report.when == "call": self.kept[name] = report
        what, of, at = os.environ["CTRL"].split(":")
        if name == at and report.when == "setup" and of in self.kept:
            new = copy.copy(self.kept[of]); new.outcome = {"back": "rerun", "fail": "failed"}[what]
            if what == "fail": new.longrepr = "late"
            for key in ("node", "worker_id"): new.__dict__.pop(key, None)
            self.busy = True
            try: self.config.hook.pytest_runtest_logreport(report=new)
            finally: self.busy = False
'''
late = {"pyproject.toml": T + LIST, **both, "conftest.py": CTRL}
for at, name in ("o", "logout"), ("c", "cleanup"):
    go(f"prototype: login fails, taken back when {name} begins", late, FAIL="l", CTRL=f"back:test_l:test_{at}")
    go(f"prototype: login passes, a failure of it comes when {name} begins", late, CTRL=f"fail:test_l:test_{at}")
FIVE = '[tool.pytest]\nwaves = ["i", "l", "p", "o", "c", "z"]\n'
five = {"pyproject.toml": FIVE, "conftest.py": CTRL, "test_m.py": TESTS.replace('W("install")', 'W("i")').replace('W("web/login")', 'W("l")').replace('W("web/pages")', 'W("p")').replace('W("web/logout")', 'W("o")').replace('W("cleanup")', 'W("c")').replace('W("last")', 'W("z")')}
go("0.3.0, six waves: l fails, taken back when o begins", five, src=OLD, FAIL="l", CTRL="back:test_l:test_o")
go("0.3.0, six waves: l passes, a failure of it comes when o begins", five, src=OLD, CTRL="fail:test_l:test_o")

print("=== finding 9: comments in an entry")
one = {"test_m.py": 'import pytest\n@pytest.mark.wave("web/login")\ndef test_a(): pass\n'}
for title, files in {
    "TOML, # pages,": {"pyproject.toml": T + 'waves = ["""web/{\n  login,\n  # pages,\n  logout,\n}"""]\n'},
    "TOML, #pages,": {"pyproject.toml": T + 'waves = ["""web/{\n  login,\n  #pages,\n  logout,\n}"""]\n'},
    "ini, # pages,": {"pytest.ini": '[pytest]\nwaves =\n  web/{\n    login,\n    # pages,\n    logout,\n  }\n'},
    "ini, login,  # first": {"pytest.ini": '[pytest]\nwaves =\n  web/{\n    login,  # first\n    logout,\n  }\n'}}.items():
    go(title, {**files, **one}, modes=("",))

print("=== finding 11d: one node id in two subwaves")
STACK = '''
import pytest
@pytest.mark.parametrize("a", [pytest.param("z", marks=pytest.mark.wave("web/login")), pytest.param("y-z", marks=pytest.mark.wave("web/pages"))])
@pytest.mark.parametrize("b", ["x-y", "x"])
def test_one(a, b): pass
'''
go("two cases with one node id", {"pyproject.toml": T + LIST, "test_m.py": STACK}, modes=("",))

print("=== finding 12: values that are no strings, [tool.pytest.ini_options]")
O = "[tool.pytest.ini_options]\n"
for src, name in (OLD, "0.3.0"), (SUB, "prototype"):
    for env in "new", "low":
        go(f"{name}, {env}: a table in place of the list", {"pyproject.toml": O + 'waves = {web = ["login", "pages"]}\n', "test_m.py": "def test_a(): pass\n"}, modes=("",), src=src, env=env)
    go(f"{name}: an array in the list, a test with a marker", {"pyproject.toml": O + 'waves = ["install", ["login", "pages"]]\n', "test_m.py": 'import pytest\n@pytest.mark.wave("install")\ndef test_a(): pass\n'}, modes=("",), src=src)
    go(f"{name}: an array in the list, a test without a wave", {"pyproject.toml": O + 'waves = ["install", ["login", "pages"]]\n', "test_m.py": "def test_a(): pass\n"}, modes=("",), src=src)
go("prototype: a number between the pieces of an entry", {"pyproject.toml": O + 'waves = ["web/{login,", 1, "pages}"]\n', **one}, modes=("",))
