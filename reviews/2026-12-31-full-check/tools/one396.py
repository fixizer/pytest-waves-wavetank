"""Entry 396 with the text of b61c510: the one test that has to notice it, alone, five times with the change and without.

    python -B one396.py CLONE
"""
import os, re, shutil, sys, tempfile, time
from pathlib import Path
clone = Path(sys.argv[1]).resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(clone / "tests"))
import mutation_check as check
for name in [n for n in os.environ if n in ("CI", "FORCE_COLOR", "PY_COLORS", "NO_COLOR") or n.startswith(("PYTEST", "PYTHON", "GIT_"))]:
    del os.environ[name]
entry = check.MUTATIONS[395]
print(entry.name)
root = Path(tempfile.mkdtemp(prefix="e396-"))
for change in (True, False):
    for n in range(5):
        home = root / f"{change}{n}"; home.mkdir()
        source = check._copy(home / "src")
        module = source / "pytest_waves" / entry.file
        text = module.read_text(encoding="utf-8")
        assert text.count(entry.old) == 1
        if change: module.write_text(text.replace(entry.old, entry.new), encoding="utf-8")
        started = time.time()
        done = check._run([*check._pytest(0), "tests/test_whole.py::test_collector_that_pytest_collected_is_not_collected_again"], source)
        print("with the change" if change else "without a change", n, "exit", done.returncode if hasattr(done, "returncode") else done[0], [t.rpartition("[")[2] for t in done.failed], done.output.strip().splitlines()[-1][:80], round(time.time() - started, 1), "s", flush=True)
shutil.rmtree(root)
