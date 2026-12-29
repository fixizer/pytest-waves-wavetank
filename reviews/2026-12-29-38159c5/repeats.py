"""repeats.py [WORDS...]: real plugins that run tests once more, with groups that stop at their first failure: the results of each test in their order

Sources: none (no pytest-waves), 0.2.1, always (guard.patch, where the failed test always runs again), plain (retry.patch without the exception
for tests with a failed report) and new (retry.patch).  The runner of buildkite-test-collector gets its batches from a stand-in for its server."""
import http.server, itertools, json, os, pathlib, re, shutil, socketserver, subprocess, sys, tempfile, threading, concurrent.futures as cf
F = pathlib.Path("$SP"); PY = F / f"envs/{os.environ.get('RPY', 'plug')}/bin/python"      # plug: Python 3.13, pytest 9.2.0; low311: Python 3.11, pytest 9.0.0
SRC = {"none": None, "0.2.1": F / "v0.2.1/src", "always": F / "guard/src", "plain": F / "tmp/plain-src", "new": pathlib.Path(os.environ.get("NEW", F / "retry/src"))}
shutil.rmtree(SRC["plain"], ignore_errors=True); shutil.copytree(SRC["new"], SRC["plain"]); p = SRC["plain"] / "pytest_waves/plugin.py"; t = p.read_text()
old = "self._had_failure.add(test)"; assert t.count(old) == 1; p.write_text(t.replace(old, "pass"))
CONF = """
import pathlib
def pytest_runtest_logreport(report):
    if report.when == "call" or report.outcome != "passed":
        with open(pathlib.Path(__file__).with_name("log"), "a") as f: f.write(f"{report.nodeid.split('[ ')[0].split('::')[-1]} {report.outcome}{' in teardown' if report.when == 'teardown' else ''}\\n")
"""
ENOUGH = """
import pytest
STARTS = []
@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    STARTS.append(item); result = yield
    if len(STARTS) >= 4 * len(item.session.items): item.session.shouldstop = "four times"
    return result
"""
HEAD = "import pathlib, pytest\nHERE = pathlib.Path(__file__)\ndef times(name):\n    p = HERE.with_name(name + '.n'); n = len(p.read_text()) + 1 if p.exists() else 1; p.write_text('x' * n); return n\n"
MARK = "pytestmark = [pytest.mark.wave('main'), pytest.mark.wave_group(by='module', stop_on_failure=True)]\n"
def mod(letter, *bodies, torn=""):
    fixture = f"@pytest.fixture(scope='module', autouse=True)\ndef browser():\n    yield\n    {torn}\n" if torn else ""
    return HEAD + MARK + fixture + "".join(f"def test_{letter}{n}(): {b}\n" for n, b in enumerate(bodies, 1))
FOUR = {"test_a.py": mod("a", "pass", "assert False", "pass"),                       # the test in the middle fails
        "test_b.py": mod("b", "assert False", "pass"),                              # the first test fails
        "test_c.py": mod("c", "pass", "assert times('c2') > 1", "pass"),            # the test in the middle fails once
        "test_d.py": mod("d", "pass", "pass")}                                      # none fails
ONCE = "assert times('torn') > 1"
TORN = {"test_a.py": mod("a", "pass", "assert False", "pass", torn="assert False"), "test_b.py": mod("b", "assert False", "pass", torn="assert False")}
FLAKY = {"test_f.py": mod("f", "assert times('f1') > 1", "assert False", "pass")}     # the first test passes in its second attempt, the next one fails
FLAKY2 = {"test_h.py": mod("h", "assert times('h1') > 1", "assert False")}            # the same without a third test
CLASS = {"test_g.py": HEAD + "@pytest.mark.wave('main')\n@pytest.mark.wave_group(by='class', stop_on_failure=True)\nclass TestG:\n    def test_g1(self): pass\n    def test_g2(self): assert times('g2') > 1\n    def test_g3(self): assert False\n    def test_g4(self): pass\n"}
# a test with parameters between two others, one that is the first of its file, and a group of two files, in each of which one case fails
CASES_OF = "@pytest.mark.parametrize('n', [1, 2, 3])\ndef test_{0}(n): assert n != 2\n"
PARAMS = {"test_p.py": HEAD + MARK + "def test_p0(): pass\n" + CASES_OF.format("p1") + "def test_p2(): pass\n", "test_q.py": HEAD + MARK + CASES_OF.format("q1") + "def test_q2(): pass\n"}
def named(fails): return {f"test_{x}.py": HEAD + "pytestmark = [pytest.mark.wave('main'), pytest.mark.wave_group('xy', stop_on_failure=True)]\n" + "".join(f"def test_{x}{n}(): assert {x + str(n) != fails}\n" for n in (1, 2, 3)) for x in "xy"}
NAMED, FIRST = named("y2"), named("x2")
CLASSES = {"test_k.py": HEAD + MARK + "class TestK:\n    def test_k1(self): pass\n    def test_k2(self): assert False\n    def test_k3(self): pass\ndef test_k4(): pass\n"}
# a group of two files that have tests of other groups as well
MIXED = {f"test_{x}.py": HEAD + "pytestmark = pytest.mark.wave('main')\n@pytest.mark.wave_group('xy', stop_on_failure=True)\n" + f"def test_{x}1(): assert {x != 'x'}\ndef test_{x}2(): pass\n" for x in "xy"}
LAST = {"test_e.py": mod("e", "pass", "pass", "assert False")}                          # the last test fails
A, B, E = "test_a.py", "test_b.py", "test_e.py"; E1, E2, E3 = (f"{E}::test_e{n}" for n in (1, 2, 3)); F1, F2 = "test_f.py::test_f1", "test_f.py::test_f2"; A1, A2, A3, B1, B2, C2 = (f"test_{t[0]}.py::test_{t}" for t in "a1 a2 a3 b1 b2 c2".split())
P = ["-m", "pytest", "-p"]; STRESS = [*P, "pytest_stress.pytest_stress", "--seconds", "1"]; RUN = ["-m", "buildkite_test_collector.pytest_runner", "-p", "buildkite-test-collector"]; RERUN = ["-p", "pytest_rerunfailures"]
CASES = {  # name: arguments, batches of the runner, modules, lines for pytest.ini
 "plain": (["-m", "pytest"], None, FOUR, ""), "stress": (STRESS, None, FOUR, ""), "stress, torn": (STRESS, None, TORN, ""), "stress with reruns = 1": (STRESS + RERUN, None, FOUR, "reruns = 1\n"),
 "stress with reruns = 1, a flaky test before it": (STRESS + RERUN, None, FLAKY, "reruns = 1\n"), "stress with reruns = 1, a flaky test before it, the whole group": (STRESS + RERUN, None, FLAKY2, "reruns = 1\n"), "stress, a group of one test": (STRESS, None, {B: mod("b", "assert False")}, ""), "stress --forked": (STRESS[:-1] + ["6", "-p", "pytest_forked", "--forked"], None, FOUR, ""),
 "loop --seconds": ([*P, "pytest_loop", "--seconds", "1"], None, FOUR, ""), "loop --loop 3": ([*P, "pytest_loop", "--loop", "3"], None, FOUR, ""),
 "loop 2.0.4 --seconds": ([*P, "pytest_loop", "--seconds", "1"], None, FOUR, ""), "loop 2.0.4 --loop 3": ([*P, "pytest_loop", "--loop", "3"], None, FOUR, ""),
 "loop 2.0.4 --seconds, torn": ([*P, "pytest_loop", "--seconds", "1"], None, TORN, ""), "loop 2.0.4 --seconds, a group of one test": ([*P, "pytest_loop", "--seconds", "1"], None, {B: mod("b", "assert False")}, ""),
 "loop 2.0.4 --seconds with reruns = 1": ([*P, "pytest_loop", "--seconds", "1"] + RERUN, None, FOUR, "reruns = 1\n"),
 "run-parallel --forever": ([*P, "pytest_run_parallel.plugin", "--forever"], None, FOUR | {"conftest.py": CONF + ENOUGH}, ""),
 "rerunfailures": ([*P, "pytest_rerunfailures", "--reruns", "2"], None, FOUR, ""), "retry": ([*P, "pytest_retry.retry_plugin", "--retries", "2"], None, FOUR, ""),
 "flaky": ([*P, "flaky.flaky_pytest_plugin", "--force-flaky", "--max-runs", "3"], None, FOUR, ""), "rerun-all": ([*P, "pytest_rerun_all.plugin", "--rerun-iter", "2"], None, FOUR, ""),
 "repeat": ([*P, "pytest_repeat", "--count", "2"], None, FOUR, ""), "flakefinder": ([*P, "pytest_flakefinder", "--flake-finder", "--flake-runs", "2"], None, FOUR, ""),
 "rerunclassfailures": ([*P, "pytest_rerunclassfailures.pytest_rerunclassfailures", "--rerun-class-max", "2", "--rerun-delay", "0"], None, CLASS, ""),
 "runner, failed ones": (RUN, [list(FOUR), [A2, B1, C2], [A2, B1], [A2, B1]], FOUR, ""),
 "runner, one at a time": (RUN, [[f] for f in FOUR] + [[A2], [B1], [C2], [A2], [B1]], FOUR, ""),
 "runner, files again": (RUN, [list(FOUR)] + [list(FOUR)[:3]] * 3, FOUR, ""),
 "runner, files again, then failed ones": (RUN, [[A, B]] * 3 + [[A2, B1]] * 3, FOUR, ""),
 "runner, all that did not pass": (RUN, [[A, B]] + [[A2, A3]] * 3, FOUR, ""),
 "runner, skipped one between": (RUN, [[A], [A3], [A2], [A3], [A2], [A2]], FOUR, ""),
 "runner, a file in parts, all that did not pass": (RUN, [[A1], [A2, A3], [A2, A3], [A2]], FOUR, ""),
 "runner, a whole file, all that did not pass": (RUN, [[A1, A2, A3], [A2, A3], [A2]], FOUR, ""),
 "runner, torn, failed ones": (RUN, [[A, B]] + [[A2, A3, B1, B2]] * 3, TORN, ""),
 "runner, torn, a file in two batches, the two with a failed report": (RUN, [[B1, B2], ["test_b.py::test_b3"], [B1, B2], [B1, B2]], {B: mod("b", "assert False", "pass", "pass", torn="assert False")}, ""),
 "runner, torn once, failed ones": (RUN, [[A, B]] + [[A2, A3, B1, B2]] * 3, {A: mod("a", "pass", "assert False", "pass", torn=ONCE), B: mod("b", "assert False", "pass", torn="assert times('b') > 1")}, ""),
 "runner, torn, reruns = 1, the failed one": (RUN + RERUN, [[A, B]] + [[A2, B1]] * 2, TORN, "reruns = 1\n"),
 "runner, reruns = 1, the failed attempts": (RUN + RERUN, [["test_f.py"]] + [[F1, F2]] * 2, FLAKY, "reruns = 1\n"),
 "runner, reruns = 1, the failed attempts, the whole group": (RUN + RERUN, [["test_h.py"]] + [["test_h.py::test_h1", "test_h.py::test_h2"]] * 2, FLAKY2, "reruns = 1\n"),
 "stress, parameters": (STRESS, None, PARAMS, ""), "stress, a group of two files": (STRESS, None, NAMED, ""),
 "runner, a test with parameters by its function": (RUN, [list(PARAMS)] + [["test_p.py::test_p1", "test_q.py::test_q1"]] * 2, PARAMS, ""),
 "runner, a group of two files, the second file": (RUN, [list(NAMED)] + [["test_y.py"]] * 2, NAMED, ""),
 "runner, a group of two files, both again": (RUN, [list(NAMED)] * 3, NAMED, ""),
 "runner, a group of two files, both again in two batches": (RUN, [list(NAMED)] + [["test_x.py"], ["test_y.py"]] * 2, NAMED, ""),
 "runner, a file, and again in two batches": (RUN, [[A]] + [[A1], [A2, A3]] * 2, FOUR, ""),
 "runner, a group of two files, the first file": (RUN, [list(FIRST)] + [["test_x.py"]] * 2, FIRST, ""),
 "runner, the first class of a module by its name": (RUN, [["test_k.py"]] + [["test_k.py::TestK"]] * 2, CLASSES, ""),
 "runner, a group of two files with other tests, one by one and then both": (RUN, [["test_x.py"], ["test_y.py"]] + [list(MIXED)] * 2, MIXED, ""),
 "runner, a group of two files with other tests, both each time": (RUN, [list(MIXED)] * 3, MIXED, ""),
 "runner, a group of one test": (RUN, [[B], [B1], [B1]], {B: mod("b", "assert False")}, ""),
 "runner, a file in parts": (RUN, [[E3], [E1, E2], [E3], [E], [E]], LAST, ""),
 "runner, a file in parts, the rest with the failed one": (RUN, [[E3], [E], [E], [E3]], LAST, ""),
}
def serve(path, batches):
    left = list(batches)
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def address_string(self): return "x"
        def answer(self, code, value):
            data = json.dumps(value).encode(); self.send_response(code); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if self.path.endswith("/sessions"): return self.answer(201, {"session_id": "s", "poll": {"max_wait_ms": 1000}})
            if self.path.endswith("/batches"):
                if left: return self.answer(200, {"type": "batch", "batch": {"id": f"b{len(left)}", "tests": [{"format": "selector", "value": t} for t in left.pop(0)]}})
                return self.answer(200, {"type": "done", "reason": "plan_completed"})
            return self.answer(200, {})
        do_DELETE = do_POST
    class U(socketserver.ThreadingMixIn, socketserver.UnixStreamServer): daemon_threads = True
    server = U(path, H); threading.Thread(target=server.serve_forever, daemon=True).start(); return server
def one(case, src):
    args, batches, files, ini = CASES[case]; top = pathlib.Path(tempfile.mkdtemp(dir=F / "tmp", prefix="r-"))
    try:
        (top / "p").mkdir(); waves = "waves = main\n" if SRC[src] else "markers =\n    wave\n    wave_group\n"
        for f, t in {"pytest.ini": f"[pytest]\n{waves}{ini}", "conftest.py": CONF, **files}.items(): (top / "p" / f).write_text(t)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "BUILDKITE"))} | {"PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "TMPDIR": str(top)}
        env["PYTHONPATH"] = ":".join([str(p) for p in [SRC[src]] if p] + ([str(F / "pytest-loop-2.0.4")] if "2.0.4" in case else [str(F / "plugins-3.11")] if "RPY" in os.environ else [str(F / "rerunclassfailures")] if "class" in case else []))
        server = None
        if batches: env["BUILDKITE_TEST_ENGINE_RUNNER_SOCKET"] = str(top / "s"); server = serve(str(top / "s"), batches)
        p = subprocess.run([str(PY), *args, "-p", "no:cacheprovider", "-q", *(["-p", "pytest_waves.plugin"] if SRC[src] else [])], cwd=top / "p", env=env, capture_output=True, text=True, timeout=90)
        if server: server.shutdown(); server.server_close()
        got = {}
        for line in ((top / "p/log").read_text().splitlines() if (top / "p/log").exists() else []): test, outcome = line.split(" ", 1); got.setdefault(test, []).append(outcome)
        short = {t: ", ".join(f"{k}*{n}" if (n := len(list(g))) > 1 else k for k, g in itertools.groupby(o)) for t, o in sorted(got.items())}
        return p.returncode, short, [l[:150] for l in (p.stdout + p.stderr).splitlines() if re.match(r"ERROR: |INTERNALERROR> \w*(Error|Exception)", l)]
    finally: shutil.rmtree(top, ignore_errors=True)
names = [c for c in CASES if not sys.argv[1:] or any(w in c for w in sys.argv[1:])]
with cf.ThreadPoolExecutor(8) as pool: got = dict(zip([(c, s) for c in names for s in SRC], pool.map(lambda a: one(*a), [(c, s) for c in names for s in SRC])))
for c in names:
    print(f"== {c}")
    for s in SRC:
        code, short, why = got[c, s]; print(f"  {s:<6} exit {code} " + "; ".join(f"{t.replace('test_', '')}: {o}" for t, o in short.items())[:1200] + "".join("\n         " + w for w in why[:1]))
