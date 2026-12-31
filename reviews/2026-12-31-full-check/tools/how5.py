"""How does each entry of the list die?  (after the check only: it runs tests)

    python -B how5.py CLONE ROWS OUT JOBS [FIRST LAST]

CLONE is a checkout of the commit of the check, ROWS the rows.json of raw5.py.  For every entry killed in a part, the
tests that its line lists (four at most) run once more, alone and together, with the change of the entry and with short
tracebacks.  Each failure is an assertion of the test, a limit of time, or one with an error inside of the plugin in
what the inner run printed.  An entry none of whose failures is a plain assertion is listed: it is read by hand whether
it dies for the rule that it breaks or only because the changed code crashes.
"""
import collections, json, os, re, shutil, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

clone, rows, out, jobs = Path(sys.argv[1]).resolve(), json.load(open(sys.argv[2])), Path(sys.argv[3]).resolve(), int(sys.argv[4])
first, last = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (1, 10**9)
sys.dont_write_bytecode = True
sys.path.insert(0, str(clone / "tests"))
import mutation_check as check
for name in [n for n in os.environ if n in ("CI", "FORCE_COLOR", "PY_COLORS", "NO_COLOR") or n.startswith(("PYTEST", "PYTHON", "GIT_"))]:
    del os.environ[name]
out.mkdir(parents=True, exist_ok=True)
by_name = {m.name: m for m in check.MUTATIONS}
chosen = sorted((r for r in rows if not r["by_name"] and r["xdist"] == "3.9.0" and r["verdict"] == "killed" and r["tests"] and first <= r["number"] <= last), key=lambda r: r["number"])
root = Path(tempfile.mkdtemp(prefix="how-"))
ERRORS = r"(?:NameError|AttributeError|TypeError|KeyError|IndexError|ValueError|UnboundLocalError|ImportError|ModuleNotFoundError|RecursionError|RuntimeError|NotImplementedError|StopIteration|SyntaxError|IndentationError|AssertionError|FileNotFoundError|OSError|JSONDecodeError)"

def sections(text):
    """The failures of the outer run: the name in the header and the text of each."""
    body = text.partition("= FAILURES =")[2] or text.partition("= ERRORS =")[2]
    body = body.partition("= short test summary info =")[0]
    parts = re.split(r"(?m)^_{3,} (.+?) _{3,}$", body)
    return list(zip(parts[1::2], parts[2::2]))

def kind(text):
    own, _, captured = text.partition("Captured stdout")
    errors = [e for e in re.findall(r"^E   +(\S.*)$", own, re.M)]
    line = next((e for e in errors if e), "")[:240]
    if re.search(r"TimeoutExpired|did not end within|Timeout >|pexpect.*TIMEOUT", own):
        return "time", line, ""
    # An error inside of the plugin: the frame before it lies in pytest_waves, in a traceback of the inner run.
    crash = re.search(rf"(?s)pytest_waves/\w+\.py.{{0,600}}?\b({ERRORS}\b[^\n]*)", captured)
    if "INTERNALERROR" in captured:
        found = re.findall(rf"INTERNALERROR>[^\n]*\b({ERRORS}\b[^\n]*)", captured)
        return "internal error", line, (found or [""])[-1][:240]
    if crash:
        return "error in the plugin", line, crash[1][:240]
    return "assertion", line, ""

def one(row):
    entry = by_name[row["name"]]
    home = root / str(row["number"])
    home.mkdir()
    source = check._copy(home / "src")
    module = source / "pytest_waves" / entry.file
    text = module.read_text(encoding="utf-8")
    assert text.count(entry.old) == 1, entry.name
    module.write_text(text.replace(entry.old, entry.new), encoding="utf-8")
    started = time.time()
    done = check._run([*check._pytest(0), "--tb=short", *row["tests"]], source)
    shutil.rmtree(home)
    (out / f"{row['number']:04}.txt").write_text(done.output, encoding="utf-8")
    found = [(name, *kind(body)) for name, body in sections(done.output)]
    return dict(number=row["number"], name=row["name"], failed=row["failed"], listed=row["tests"], again=done.failed, seconds=round(time.time() - started, 1), kinds=found)

print(len(chosen), "entries", flush=True)
started = time.time()
with ThreadPoolExecutor(jobs) as pool:
    results = list(pool.map(one, chosen))
json.dump(results, open(out / "how.json", "w"), indent=1)
print(round(time.time() - started), "s; listed tests that did not fail again:", sum(len(set(r["listed"]) - set(r["again"])) for r in results))
for r in results:
    if set(r["listed"]) - set(r["again"]):
        print("  NOT AGAIN", r["number"], r["name"], sorted(set(r["listed"]) - set(r["again"])))
    if len(r["kinds"]) < len(r["again"]):
        print("  not every failure was read:", r["number"], len(r["kinds"]), "of", len(r["again"]))
print("failures:", dict(collections.Counter(k[1] for r in results for k in r["kinds"])))
odd = [r for r in results if not any(k[1] == "assertion" for k in r["kinds"])]
print(len(odd), "entries without a plain assertion among the listed failures:")
for r in odd:
    print(f"\n  {r['number']} ({r['failed']} failed) {r['name']}")
    for name, what, line, crash in r["kinds"]:
        print(f"      [{what}] {name}\n          {line}\n          {crash}")
shutil.rmtree(root)
