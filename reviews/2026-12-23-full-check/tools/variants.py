"""Changes that the review derives from the judgements: the whole suite against a copy with each, as the check does."""
import re, shutil, subprocess, sys, tempfile, os, time
from pathlib import Path
REPO = Path(os.environ["REPLAY_REPO"]); sys.path.insert(0, str(REPO / "tests")); sys.dont_write_bytecode = True
import mutation_check as mc
V = {
 "A 144 without the crash: an extra error for a worker that went down in a run left alone": ("plugin.py",
   "        if error is None or self._scheduler is None or self._scheduler.crash_item(node) is not None:\n",
   "        if error is None or (self._scheduler is not None and self._scheduler.crash_item(node) is not None):\n"),
 "B 40 without the crash: a value put on the report of a crash in a run left alone": ("plugin.py",
   "        if self._scheduler is not None:\n            report.waves = _attribute(self._scheduler.classification.groups[crashitem], None)\n",
   "        if self._scheduler is None:\n            report.waves = {}\n        else:\n            report.waves = _attribute(self._scheduler.classification.groups[crashitem], None)\n"),
 "E hook of pytest-xdist not optional (pytest_xdist_make_scheduler)": ("plugin.py",
   "    @pytest.hookimpl(optionalhook=True)\n    def pytest_xdist_make_scheduler", "    @pytest.hookimpl\n    def pytest_xdist_make_scheduler"),
 "F scheduler installed only for --dist load and each": ("plugin.py",
   '        if not config.getini("waves"):\n', '        if not config.getini("waves") or config.getoption("dist") not in ("load", "each"):\n'),
 "G scheduler not installed for --dist loadgroup": ("plugin.py",
   '        if not config.getini("waves"):\n', '        if not config.getini("waves") or config.getoption("dist") == "loadgroup":\n'),
}
wanted = sys.argv[1:]
root = Path(tempfile.mkdtemp(prefix="variants-", dir=os.environ["REPLAY_TMP"]))
for name, (file, old, new) in V.items():
    if wanted and name[0] not in wanted: continue
    source = mc._copy(root / name[0] / "src") if not (root / name[0]).mkdir() else None
    f = source / "pytest_waves" / file; t = f.read_text(encoding="utf-8"); assert t.count(old) == 1, name
    f.write_text(t.replace(old, new), encoding="utf-8")
    start = time.time(); code, failed, out = mc._run_tests(source)
    print(f"{'SURVIVED' if code == 0 else 'killed' if code == 1 and failed else 'BROKEN'} {name}: {len(failed)} failed, {time.time()-start:.0f} s", *failed[:6], sep="\n    ", flush=True)
shutil.rmtree(root)
