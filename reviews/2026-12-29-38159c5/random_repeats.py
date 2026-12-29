"""random_repeats.py SRC FIRST NUMBER: random projects of groups that stop, run by a loop that runs their tests in random batches

A plan is a list of batches.  In half of the plans the first one has all tests; in the others the first ones are parts of the modules, in any
order, some with tests that have failed by then.  Then come up to eight more: all tests; one whole group; the tests with a failed report, all or
some of them, or one of them; all tests that have not passed; or any one test; now and then in another order.  The loop gives each test its next
one, and the last one of a batch the session, as the runner of buildkite-test-collector does, or None, as pytest-stress does.  In a third of the
projects it runs all tests each time and gives the last one the first, as pytest-run-parallel and pytest-loop 2.0.4 do.  (LAST=next: the last one
of a batch gets the first one of the next batch, as no known plugin does, but for those that run all tests each time.)

A start of a test that has failed itself is judged by its batch, which the code does not know.  Two things have to hold without exception, since
the user's decision asks for them: where every test of the batch has had a failed report, as when a plugin runs the failed tests once more, it runs;
and where its whole group comes once more in the batch, in its order and without another test in between, it is skipped, except where those before it and
the next one all have a failed report or there are none, as in a group with one test.  And every start is held against the rule as the documents have
it, worked out from the batches: all of the group have come in earlier batches, those before it in the group come before it in this one, the one that
follows it in the group is the next, and one of these has no failed report."""
import json, os, pathlib, random, shutil, subprocess, sys, tempfile, concurrent.futures as cf
F = pathlib.Path("$SP"); PY = pathlib.Path(os.environ.get("RPY", "$SP/envs/latest/bin/python"))
src, first, number = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); LAST = os.environ.get("LAST", "session none first").split()
CONF = '''
import json, pathlib, pytest
HERE = pathlib.Path(__file__).parent; PLAN = json.loads((HERE / "plan.json").read_text()); LOG = []
def pytest_runtestloop(session):
    if session.testsfailed and not session.config.option.continue_on_collection_errors: raise session.Interrupted("errors")
    rng = __import__("random").Random(PLAN["seed"])
    def batch(kind, *what):
        if kind == "all": tests = list(session.items)
        elif kind == "group": tests = [i for i in session.items if i.nodeid.startswith(what[0] + "::")]
        elif kind == "end": tests = []
        elif kind == "part": tests = [i for i in session.items if i.nodeid in what[0] or what[1] and i.nodeid in BAD]
        elif kind == "one": tests = [rng.choice(session.items)]
        elif kind == "alone": tests = [rng.choice([i for i in session.items if i.nodeid in BAD])] if BAD else []
        elif kind == "not passed": tests = [i for i in session.items if i.nodeid not in GOOD]
        else: tests = [i for i in session.items if i.nodeid in BAD and (kind == "failed" or rng.random() < .6)]
        if PLAN["last"] != "first" and rng.random() < .08: rng.shuffle(tests)
        return kind, tests
    batches, coming = iter(PLAN["batches"]), None
    while True:
        kind, tests = coming or batch(*next(batches, ["end", [], False])); coming = None
        if kind == "end": break
        LOG.append(["batch", kind, [i.nodeid for i in tests]])
        for place, item in enumerate(tests, 1):
            if place < len(tests): after = tests[place]
            elif PLAN["last"] == "next":             # the next batch as far as it is known before this test
                while not (coming := batch(*next(batches, ["end", [], False])))[1] and coming[0] != "end": pass
                after = coming[1][0] if coming[1] else None
            else: after = {"session": session, "none": None, "first": tests[0]}[PLAN["last"]]
            item.config.hook.pytest_runtest_protocol(item=item, nextitem=after)
    (HERE / "log.json").write_text(json.dumps(LOG)); return True
BAD, GOOD = set(), set()
def pytest_runtest_logreport(report):
    if report.failed: BAD.add(report.nodeid); GOOD.discard(report.nodeid)
    elif report.when == "call" and report.passed: GOOD.add(report.nodeid)
    LOG.append([report.nodeid, report.when, report.outcome])
'''
def project(rng):
    files = {"pytest.ini": "[pytest]\nwaves = main\n", "conftest.py": CONF}; stops, names = {}, {}
    for m in range(rng.randint(1, 3)):
        name = f"test_{'abc'[m]}.py"; stop = rng.random() < .85; stops[name] = stop; names[name] = []
        text = "import pathlib, pytest\nN = {}\n" + f"pytestmark = [pytest.mark.wave('main'), pytest.mark.wave_group(by='module', stop_on_failure={stop})]\n"
        if rng.random() < .35: text += "@pytest.fixture(scope='module', autouse=True)\ndef torn():\n    yield\n    assert False\n"
        for n in range(1, rng.randint(1, 5) + 1):
            fails = rng.choice([[], [], [], [1], [1, 2], [2], [1, 2, 3, 4, 5, 6, 7, 8, 9]]); where = rng.choice(["call", "call", "setup", "teardown"])
            count = f"N[{n}] = N.get({n}, 0) + 1\n    assert N[{n}] not in {fails}"; names[name].append(f"{name}::test_{n}")
            if where == "call": text += f"def test_{n}():\n    {count}\n"
            else: text += f"@pytest.fixture\ndef f{n}():\n    {'yield' + chr(10) + '    ' if where == 'teardown' else ''}{count}\ndef test_{n}(f{n}): pass\n"
        files[name] = text
    if rng.random() < .5: batches = [["all"]]
    else:                                        # each module in one to three parts; the parts in any order, some two of them in one batch
        parts = []
        for tests in names.values():
            size = rng.randint(1, 3); given = [rng.randrange(size) for _ in tests]; parts += [p for k in range(size) if (p := [t for t, g in zip(tests, given) if g == k])]
        rng.shuffle(parts); batches = []
        while parts: batches.append(["part", sum((parts.pop() for _ in range(min(len(parts), rng.choice([1, 1, 2])))), []), rng.random() < .3])
    batches += [rng.choice([["all"], ["all"], ["group", rng.choice(list(stops))], ["group", rng.choice(list(stops))], ["failed"], ["failed"], ["some"], ["alone"], ["alone"], ["not passed"], ["one"]]) for _ in range(rng.randint(1, 8))]
    last = LAST[rng.randrange(len(LAST))]
    if last == "first": batches = [["all"]] * len(batches)
    files["plan.json"] = json.dumps({"seed": rng.random(), "batches": batches, "last": last}); return files, stops, names
def judge(log, stops, names, last):
    """what is otherwise than it has to be, and how often a test that has failed itself was skipped or ran, by its batch"""
    wrong, counts, starts = [], {}, []
    for entry in log:
        if entry[0] == "batch": starts.append(entry); continue
        if entry[1] == "setup": starts.append([entry[0], []])
        starts[-1][1].append(tuple(entry[1:]))
    came, failed, own, batch, place, all_failed = set(), set(), set(), None, 0, False     # came: in an earlier batch
    for s in starts:
        if s[0] == "batch": came |= set(batch[2]) if batch else set(); batch, place, all_failed = s, 0, set(s[2]) <= failed; continue
        test, reports = s; tests = batch[2]; group = names[test.split("::")[0]]; at = group.index(test); skipped = ("setup", "skipped") in reports
        before, follower = group[:at], group[at + 1:at + 2]; after = tests[place + 1] if place + 1 < len(tests) else tests[0] if last == "first" else None
        whole = came >= set(group) and any(tests[n:n + len(group)] == group for n in range(len(tests)))
        if not stops[test.split("::")[0]] or not any(t in failed for t in group): want = False
        elif test not in own: want = True
        else:
            shows = [t for t in before + follower if t not in failed]
            want = bool(came >= set(group) and set(before) <= set(tests[:place]) and follower in ([], [after]) and shows)
            others = [t for t in tests if t in group and t != test]
            kind = "in a batch of tests that all have a failed report" if all_failed else "with its whole group" + ("" if shows else ", those before it and the next one all with a failed report" if len(group) > 1 else ", a group of one test") if whole \
                else "alone of its group" if not others else "with its whole group or a part of it, some for the first time" if not came >= set(others) else "with its whole group, but not in its order or with other tests in between" if len(others) == len(group) - 1 else "with a part of its group"
            kind += f": {'skipped' if skipped else 'ran'}"; counts[kind] = counts.get(kind, 0) + 1
            if all_failed and skipped or whole and shows and not skipped: wrong.append((batch[1], test, "against the decision", reports))
        if want != skipped: wrong.append((batch[1], test, "want " + ("skip" if want else "run"), reports))
        place += 1
        if any(o == "failed" for _, o in reports):
            failed.add(test)
            if not skipped: own.add(test)
    return wrong, counts
def one(seed):
    rng = random.Random(seed); files, stops, names = project(rng); top = pathlib.Path(tempfile.mkdtemp(dir=F / "tmp", prefix="rr-"))
    try:
        for f, t in files.items(): (top / f).write_text(t)
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST")} | {"PYTHONPATH": src, "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(top)}
        p = subprocess.run([str(PY), "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=top, env=env, capture_output=True, text=True, timeout=120)
        if not (top / "log.json").exists(): return seed, [("no log", p.returncode, (p.stdout + p.stderr)[-300:])], {}
        wrong, counts = judge(json.loads((top / "log.json").read_text()), stops, names, json.loads(files["plan.json"])["last"]); return seed, wrong, counts
    finally: shutil.rmtree(top, ignore_errors=True)
total = {}; bad = against = 0
with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", 12))) as pool:
    for seed, wrong, counts in pool.map(one, range(first, first + number)):
        for k, v in counts.items(): total[k] = total.get(k, 0) + v
        if wrong: bad += 1; against += any(w[2] == "against the decision" for w in wrong); print(seed, wrong[:2]) if bad <= 6 else None
print(f"{number} projects, {bad} otherwise than the rule, {against} of them against the decision"); [print(f"{n:6}  {k}") for k, n in sorted(total.items())]
