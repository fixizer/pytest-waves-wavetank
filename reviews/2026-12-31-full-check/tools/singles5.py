"""Run the recorded failing tests of the entries with few of them again, alone, and say how each fails (after the check only).

    python -B singles5.py CLONE ROWS OUT JOBS [MOST [TIMES]]

CLONE is a checkout of the commit of the check, ROWS the rows.json of raw5.py.  Every entry whose line in a part has at
most MOST failing tests (1 without it) runs with exactly the tests that its line lists, TIMES times (5 without it), and
the first output is kept.  Each test runs as often without a change.  For each entry: how often all of them failed
again, and how the first of them failed: by an assertion of the test, at a limit of time, or with an error inside of the
plugin in what the inner run printed, which is then looked at by hand.
"""
import collections, json, os, re, shutil, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

clone, rows, out, jobs = Path(sys.argv[1]).resolve(), json.load(open(sys.argv[2])), Path(sys.argv[3]).resolve(), int(sys.argv[4])
most = int(sys.argv[5]) if len(sys.argv) > 5 else 1
times = int(sys.argv[6]) if len(sys.argv) > 6 else 5
sys.dont_write_bytecode = True
sys.path.insert(0, str(clone / "tests"))
import mutation_check as check
for name in [n for n in os.environ if n in ("CI", "FORCE_COLOR", "PY_COLORS", "NO_COLOR") or n.startswith(("PYTEST", "PYTHON", "GIT_"))]:
    del os.environ[name]
out.mkdir(parents=True, exist_ok=True)
by_name = {m.name: m for m in check.MUTATIONS}
chosen = [r for r in rows if not r["by_name"] and r["xdist"] == "3.9.0" and r["verdict"] == "killed" and r["failed"] and r["failed"] <= most]
root = Path(tempfile.mkdtemp(prefix="singles-"))
CRASH = re.compile(r"INTERNALERROR|\b(?:NameError|AttributeError|TypeError|KeyError|IndexError|ValueError|UnboundLocalError|ImportError|ModuleNotFoundError|RecursionError|AssertionError|RuntimeError|StopIteration|SyntaxError|IndentationError)\b[^\n]*")

def run(source, tests):
    started = time.time()
    done = check._run([*check._pytest(0), "--tb=short", *tests], source)
    return done, round(time.time() - started, 1)

def how(text):
    """What the short tracebacks and the captured output of the outer run say."""
    errors = re.findall(r"^E   +(.*)$", text, re.M)
    first = next((e for e in errors if e.strip()), "")
    inner = [m[0] for m in CRASH.finditer(text) if "INTERNALERROR" in m[0] or True]
    plugin = re.findall(r"src/pytest_waves/\w+\.py[:\"][^\n]*", text)
    kind = "time" if re.search(r"TimeoutExpired|did not end within|Timeout", text) else "crash" if "INTERNALERROR" in text or plugin else "assertion"
    return kind, first[:200], plugin[:2]

def one(row):
    entry = by_name[row["name"]]
    home = root / str(row["number"])
    home.mkdir()
    source = check._copy(home / "src")
    module = source / "pytest_waves" / entry.file
    text = module.read_text(encoding="utf-8")
    assert text.count(entry.old) == 1, entry.name
    module.write_text(text.replace(entry.old, entry.new), encoding="utf-8")
    again, took, kind = 0, [], None
    for number in range(times):
        done, seconds = run(source, row["tests"])
        took.append(seconds)
        again += sorted(done.failed) == sorted(row["tests"])
        if number == 0:
            kind = how(done.output)
            (out / f"{row['number']:04}.txt").write_text(done.output, encoding="utf-8")
        if sorted(done.failed) != sorted(row["tests"]):
            (out / f"{row['number']:04}-run{number}.txt").write_text(done.output, encoding="utf-8")
    shutil.rmtree(home)
    return dict(number=row["number"], name=row["name"], tests=row["tests"], again=again, times=times, seconds=max(took), kind=kind[0], error=kind[1], plugin=kind[2])

print(len(chosen), "entries with at most", most, "failing tests", flush=True)
results = []
with ThreadPoolExecutor(jobs) as pool:
    for result in pool.map(one, chosen):
        results.append(result)
        if result["again"] != times:
            print("NOT EVERY TIME", result, flush=True)
    json.dump(results, open(out / "singles.json", "w"), indent=1)
    tests = sorted({t for r in chosen for t in r["tests"]})
    source = check._copy(root / "plain-src")
    def plain(item):
        number, share = item
        home = root / f"plain{number}"
        home.mkdir()
        return run(check._copy(home / "src"), share)[0]
    shares = [tests[k::jobs] for k in range(jobs) if tests[k::jobs]] * times
    bad = [d for d in pool.map(plain, enumerate(shares)) if not d.passed]
print("without a change:", len(shares), "runs,", len(bad), "failed", [d.failed for d in bad])
print("every time:", sum(r["again"] == times for r in results), "of", len(results))
print("how the first run failed:", dict(collections.Counter(r["kind"] for r in results)))
for r in results:
    if r["kind"] != "assertion":
        print(f"  {r['number']} [{r['kind']}] {r['name']}\n      {r['tests'][0]}\n      {r['error']}\n      {r['plugin']}")
shutil.rmtree(root)
