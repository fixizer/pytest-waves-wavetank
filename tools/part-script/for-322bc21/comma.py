"""comma.py NAME: trial (y): a tempdir trial whose temporary directory is F/sub with F a directory whose name holds ',',
outside /tmp; after the line of the control a pytest.ini in F for 20 s.  Then the samples that name it, and
tests/mutation_records.py of the clone on the record."""
import os, shutil, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines, wait_for_no_mine_running

name = sys.argv[1]
record = R / f"{name}.txt"
F = R / "fake,y"
(F / "sub").mkdir(parents=True, exist_ok=True)
wait_for_no_mine_running()
record.unlink(missing_ok=True)
before = check_dirs(); start = time.time()
p = subprocess.Popen([PY, "-B", "docs/design/part_trials.py", "tempdir", str(F / "sub"), str(record), "--", "--part", "1/4"],
                     cwd=P / "repo", stdin=subprocess.DEVNULL, stdout=open(P / "out" / f"{name}-stdout.txt", "w"),
                     stderr=subprocess.STDOUT, start_new_session=True)
while not any(" ok        control" in l for l in verdict_lines(records_since(record, 0))):
    if p.poll() is not None:
        raise SystemExit(f"ended before the control: {p.returncode}")
    time.sleep(0.1)
(F / "pytest.ini").write_text("[pytest]\n")
print(f"  {F / 'pytest.ini'} put for 20 s", flush=True)
time.sleep(20)
(F / "pytest.ini").unlink()
code = p.wait()
print(f"  exit code {code}")
text = record.read_text(errors="replace")
print(f"  samples that name it: {sum(1 for l in text.splitlines() if ' sample: ' in l and 'pytest.ini' in l)}; "
      f"'this run' lines that name it: {sum(1 for l in text.splitlines() if ' this run: ' in l and 'pytest.ini' in l)}")
for l in text.splitlines():
    if "pytest.ini" in l:
        print("    " + l[:260]); break
done = subprocess.run([PY, "-B", "tests/mutation_records.py", "--tests", "28", str(record)], cwd=P / "repo",
                      capture_output=True, text=True)
print(f"  tests/mutation_records.py: exit code {done.returncode}")
for l in done.stdout.splitlines():
    if "pytest.ini" in l or "no record" in l or "exit code" in l:
        print("    " + l[:260])
old = subprocess.run([PY, "-B", "tests/mutation_records.py", "--tests", "28", str(record)], cwd=P / "old",
                     capture_output=True, text=True)
print(f"  tests/mutation_records.py of e8d91e0 on the same record: exit code {old.returncode}: "
      + " / ".join(l for l in old.stdout.splitlines() if "no record" in l or "line " in l or "exit code" in l)[:300])
time.sleep(0.5)
new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
left = mine_left([str(P / "repo")], new)
print(f"  left: processes {left or 'none'}; my check directories {new or 'none'}")
remove_dirs(new)
shutil.rmtree(F)
