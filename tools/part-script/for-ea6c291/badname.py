"""badname.py: while a process whose name in /proc/PID/stat is cut inside a UTF-8 character lives (bin/run_테스트실행기.sh),
(1) the --state form, (2) a part cut off by SIGTERM to the script alone after its control line, (3) a part that ends
normally; each record is checked for its state."""
import os, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, verdict_lines

t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f}] {text}", flush=True)
SCRIPT = str(P / "repo/tests/mutation_part.py")
bad = subprocess.Popen([str(P / "bin/run_테스트실행기.sh"), "900"], start_new_session=True)
time.sleep(0.3)
raw = Path(f"/proc/{bad.pid}/stat").read_bytes().split(b")")[0]
say(f"the process with the cut name: pid {bad.pid}, stat begins {raw!r}")
try:
    raw.decode("utf-8")
    say("ITS NAME IS VALID UTF-8: the trial does not hold")
except UnicodeDecodeError as error:
    say(f"its name is no valid UTF-8: {error}")

def show(record, size, what):
    text = records_since(record, size)
    states = [l for l in text.splitlines() if " state " in l[:40] or l.startswith("    processes") or l.startswith("    commit")]
    for l in text.splitlines():
        if (l[20:].startswith(" state ") or l.startswith(("    commit", "    processes", "    git status"))
                or " cut off " in l or " exit code: " in l or " failed: " in l or l[20:23] == " | " and l[23:32].strip() in ("ok", "killed")):
            print(f"      {what}: {l[:200]}")

try:
    record = R / "i1-state.txt"; size = record.stat().st_size if record.exists() else 0
    done = subprocess.run([PY, SCRIPT, str(record), "--state", "with a process of a cut name"], cwd=P / "repo", capture_output=True, text=True)
    say(f"(1) the --state form: exit {done.returncode}; {done.stdout.strip()[-150:]!r}; stderr {done.stderr.strip()[-150:]!r}")
    show(record, size, "i1")
    for name, action in (("i3-cut-off", "term"), ("i4-normal-end", "end")):
        record = R / f"{name}.txt"; size = record.stat().st_size if record.exists() else 0
        before = check_dirs(); start = time.time()
        script = subprocess.Popen([PY, SCRIPT, str(record), "--nice", "-10", "--cores", "4-7", "--"], cwd=P / "repo",
                                  stdin=subprocess.DEVNULL, stdout=open(P / "out" / f"{name}-stdout.txt", "w"),
                                  stderr=subprocess.STDOUT, start_new_session=True)
        if action == "term":
            while not any(" ok        control" in l for l in verdict_lines(records_since(record, size))) and script.poll() is None:
                time.sleep(0.1)
            time.sleep(4)
            os.kill(script.pid, signal.SIGTERM); sent = time.time(); say(f"({name}) SIGTERM to the script alone")
        code = script.wait(timeout=600)
        say(f"({name}) the script ended with {code}" + (f", {time.time() - sent:.2f} s after the signal" if action == "term" else ""))
        show(record, size, name)
        new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
        time.sleep(0.5)
        left = mine_left([str(P / "repo")], new)
        say(f"({name}) left: processes {left or 'none'}; my check directories {new or 'none'}")
        for p, k in left:
            os.kill(p, signal.SIGKILL)
        remove_dirs(new, say)
finally:
    os.killpg(bad.pid, signal.SIGKILL); bad.wait()
    say("the process with the cut name is ended")
