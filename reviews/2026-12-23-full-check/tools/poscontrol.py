"""Positive control: which package do the workers of an outer -n run import, and does a known killed entry die?"""
import os, subprocess, sys, tempfile, shutil
from pathlib import Path
REPO = Path(os.environ["REPLAY_REPO"]); sys.path.insert(0, str(REPO / "tests")); sys.dont_write_bytecode = True
import mutation_check as mc
root = Path(tempfile.mkdtemp(prefix="pos-", dir=os.environ["REPLAY_TMP"])); source = mc._copy(root / "src"); env = mc._environment(source)
probe = root / "probe"; probe.mkdir(); (probe / "test_p.py").write_text("import pytest_waves.plugin as m, os, sys, subprocess\ndef test_p():\n    sub = subprocess.run([sys.executable, '-c', 'import pytest_waves.plugin as m; print(m.__file__)'], capture_output=True, text=True).stdout.strip()\n    print('WORKER', os.environ.get('PYTEST_XDIST_WORKER'), m.__file__, 'SUB', sub, 'PP', os.environ.get('PYTHONPATH'))\n    assert 0\n")
for n in ([], ["-n", "2"]):
    o = subprocess.run([sys.executable, "-m", "pytest", "--no-waves", "-q", "-p", "no:cacheprovider", "--rootdir", str(probe), str(probe), *n], cwd=REPO, env=env, capture_output=True, text=True).stdout
    print(n, [l.replace(str(root), "ROOT") for l in o.split("\n") if l.startswith("WORKER")])
for number, files in ((1, None), (38, ["tests/test_parallel.py"]), (60, ["tests/test_whole.py"])):
    m = mc.MUTATIONS[number - 1]; f = source / "pytest_waves" / m.file; t = f.read_text(encoding="utf-8"); f.write_text(t.replace(m.old, m.new), encoding="utf-8")
    for n in (["-n", "4"],):
        o = subprocess.run([sys.executable, "-m", "pytest", "--no-waves", "-q", "-p", "no:cacheprovider", "--tb=no", "-rfE", *n, *(files or ["tests"])], cwd=REPO, env=env, capture_output=True, text=True).stdout
        print("entry", number, m.name[:70], n, o.strip().split("\n")[-1])
    f.write_text(t, encoding="utf-8")
shutil.rmtree(root)
