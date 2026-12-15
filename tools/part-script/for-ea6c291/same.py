"""same.py NAME: (j) a second run of the script on the record of a part that runs: the same command, the --state form,
the record through a symbolic link and through a hard link, and a record on another path with the same name; then
SIGKILL to the first run alone and at once the --state form."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines

name = sys.argv[1]
record = R / f"{name}.txt"
links = R / f"{name}-links"; links.mkdir(exist_ok=True)
SCRIPT = str(P / "repo/tests/mutation_part.py")
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
def run(*args):
    before = record.stat().st_size
    done = subprocess.run([PY, SCRIPT, *map(str, args)], cwd=P / "repo", capture_output=True, text=True)
    return done.returncode, (done.stdout + done.stderr).strip()[-160:], record.stat().st_size - before
size = record.stat().st_size if record.exists() else 0
before = check_dirs(); start = time.time()
first = subprocess.Popen([PY, SCRIPT, str(record), "--nice", "-10", "--cores", "4-7", "--"], cwd=P / "repo",
                         stdin=subprocess.DEVNULL, stdout=open(P / "out" / f"{name}-first.txt", "w"),
                         stderr=subprocess.STDOUT, start_new_session=True)
while not any(" ok        control" in l for l in verdict_lines(records_since(record, size))):
    time.sleep(0.1)
say("the first run is past its control line")
say(f"the same command again: exit, output, bytes written: {run(record, '--nice', '-10', '--cores', '4-7', '--')}")
say(f"the --state form: {run(record, '--state', 'while the part runs')}")
(links / "symlink.txt").unlink(missing_ok=True); (links / "symlink.txt").symlink_to(record)
say(f"the --state form through a symbolic link: {run(links / 'symlink.txt', '--state', 'x')}")
(links / "hardlink.txt").unlink(missing_ok=True); os.link(record, links / "hardlink.txt")
say(f"the --state form through a hard link: {run(links / 'hardlink.txt', '--state', 'x')}")
say(f"the --state form through /proc/self/root: {run('/proc/self/root' + str(record), '--state', 'x')}")
time.sleep(1)
os.kill(first.pid, signal.SIGKILL); first.wait(); say("SIGKILL to the first run alone")
say(f"at once the --state form: {run(record, '--state', 'after the first run was killed alone')}")
tail = records_since(record, size).splitlines()
at = max(i for i, l in enumerate(tail) if "a state alone" in l)
for l in tail[at:]:
    if l.startswith("    processes") or (l.strip().split() or ["x"])[0].isdigit():
        say("    " + l[:150])
# the check of the first run goes on to the end of its run, then ends
new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
deadline = time.time() + 60
while time.time() < deadline and mine_left([str(P / "repo")], new):
    time.sleep(0.5)
say(f"what is left of the first run after its check ended: {mine_left([str(P / 'repo')], new) or 'none'}; its directory: {[d for d in new if Path(d).exists()] or 'gone'}")
remove_dirs([d for d in new if Path(d).exists()], say)
counts = {}
for l in records_since(record, size).splitlines():
    if l[20:].startswith(" tests/mutation_part.py, form 3"):
        counts[l[21:70]] = counts.get(l[21:70], 0) + 1
say(f"headers in this record since the start: {counts}")
