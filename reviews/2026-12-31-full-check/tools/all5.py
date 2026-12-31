"""All tests under some entries, with short tracebacks: is there a failure that is no crash of the changed code?

    python -B all5.py CLONE OUT JOBS WORKERS NUMBER ...

For the entries whose listed failures (four at most) were all internal errors.  Only on the cores that the caller sets.
"""
import json, os, re, shutil, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

clone, out, jobs, workers = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3]), int(sys.argv[4])
sys.dont_write_bytecode = True
sys.path.insert(0, str(clone / "tests"))
import mutation_check as check
for name in [n for n in os.environ if n in ("CI", "FORCE_COLOR", "PY_COLORS", "NO_COLOR") or n.startswith(("PYTEST", "PYTHON", "GIT_"))]:
    del os.environ[name]
out.mkdir(parents=True, exist_ok=True)
root = Path(tempfile.mkdtemp(prefix="all-"))

def one(number):
    entry = check.MUTATIONS[number - 1]
    home = root / str(number)
    home.mkdir()
    source = check._copy(home / "src")
    module = source / "pytest_waves" / entry.file
    text = module.read_text(encoding="utf-8")
    assert text.count(entry.old) == 1, entry.name
    module.write_text(text.replace(entry.old, entry.new), encoding="utf-8")
    started = time.time()
    done = check._run([*check._pytest(workers), "--tb=short", *check.TESTS], source)
    shutil.rmtree(home)
    (out / f"{number:04}.txt").write_text(done.output, encoding="utf-8")
    again = [t for t in done.failed if t.startswith("tests/")]
    print(number, len(again), "failed,", round(time.time() - started), "s", entry.name[:120], flush=True)
    return dict(number=number, name=entry.name, failed=len(again), listed=again, again=again, kinds=[])

with ThreadPoolExecutor(jobs) as pool:
    rows = list(pool.map(one, map(int, sys.argv[5:])))
json.dump(rows, open(out / "how.json", "w"), indent=1)
shutil.rmtree(root)
