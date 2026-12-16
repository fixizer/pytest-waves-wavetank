"""blockmark.py NAME (adapted to e8d91e0: paths of r32/P), inside `unshare -m`: a narrowed part (entries 3, 4, 5, 18 of my clone, NARROW_SLEEP=10) whose
standard output is a pipe that this tool reads until the "this run" line of the control, then stops reading and
fills, so that the main thread of the script blocks in a write to its output while the sampler goes on.  During the
run of the second entry (the third run of the tests) MemAvailable is set to 1048000 kB (1023 MB) for 15 s in a copy
of /proc/meminfo bound over the real one in this mount namespace only.  When the run of the fourth entry has started,
the tool reads the pipe again.  Then it prints when each run of the tests really started and ended, the lines of the
check with their times in the record, and the "this run" lines."""
import fcntl, os, re, shutil, signal, subprocess, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, check_dirs, mine_left, remove_dirs, records_since, table, below, kind, wait_for_no_mine_running

assert os.readlink("/proc/self/ns/mnt") != os.readlink("/proc/1/ns/mnt"), "run it in a mount namespace of its own"
name = sys.argv[1]
record = R / f"{name}.txt"
t0 = time.time()
def say(text): print(f"[{time.time() - t0:6.2f} {time.strftime('%H:%M:%S', time.gmtime())}] {text}", flush=True)

wait_for_no_mine_running(say)
fake = P / "fakeproc-m"; fake.mkdir(exist_ok=True)
shutil.copyfile("/proc/meminfo", fake / "meminfo"); shutil.copyfile("/proc/meminfo", fake / "meminfo.real")
subprocess.run(["mount", "--bind", str(fake / "meminfo"), "/proc/meminfo"], check=True)
real = (fake / "meminfo.real").read_text()
def put(text):
    with open(fake / "meminfo", "w") as f:
        f.write(text)

r, w = os.pipe()
reading = threading.Event(); reading.set()
got = []
def reader():
    import select
    while True:
        if not reading.is_set():
            time.sleep(0.05)
            continue
        if not select.select([r], [], [], 0.1)[0]:
            continue
        try:
            data = os.read(r, 65536)
        except OSError:
            return
        if not data:
            return
        got.append(data)
threading.Thread(target=reader, daemon=True).start()

size = record.stat().st_size if record.exists() else 0
before = check_dirs(); start = time.time()
script = subprocess.Popen([PY, str(P / "repo/tests/mutation_part.py"), str(record), "--nice", "-10", "--cores", "4-7", "--"],
                          cwd=P / "repo", stdin=subprocess.DEVNULL, stdout=w, stderr=w, start_new_session=True,
                          env={**os.environ, "NARROW_SLEEP": "10"})
runs = {}  # pid -> [start, end]
def watch_runs():
    while script.poll() is None:
        found = table()
        alive = {p for p in below(script.pid, found) if p in found and kind(found[p][2]) == "RUN" and found[p][1] != "Z"}
        for p in alive:
            runs.setdefault(p, [time.time(), None])
        for p, v in runs.items():
            if v[1] is None and p not in alive:
                v[1] = time.time()
        time.sleep(0.05)
threading.Thread(target=watch_runs, daemon=True).start()

while b"this run: " not in b"".join(got):
    if script.poll() is not None:
        raise SystemExit(f"the script ended before the control's 'this run' line: {script.returncode}: {b''.join(got)[-300:]!r}")
    time.sleep(0.05)
reading.clear(); time.sleep(0.3)
os.set_blocking(w, False)
filled = 0
try:
    while True:
        filled += os.write(w, b"#" * 4096)
except BlockingIOError:
    pass
try:
    while True:
        filled += os.write(w, b"#")
except BlockingIOError:
    pass
os.set_blocking(w, True)
say(f"the control's 'this run' line was read; the pipe is now full ({filled} bytes of mine): the script's next write to its output blocks")

def nth_run(n):
    while len(runs) < n and script.poll() is None:
        time.sleep(0.05)
nth_run(3)
time.sleep(1)
put(re.sub(r"(?m)^MemAvailable:.*$", "MemAvailable:    1048000 kB", real))
say("the third run of the tests (the second entry) runs: MemAvailable 1048000 kB for 20 s")
time.sleep(20)
put(real)
say("MemAvailable is back")
nth_run(5)
time.sleep(2)
main = Path(f"/proc/{script.pid}/task/{script.pid}/syscall").read_text().split()[0]
say(f"the run of the fourth entry has started; the main thread of the script is in system call {main} (64 = write); reading the pipe again")
reading.set()
code = script.wait()
say(f"the script ended with {code}")
os.close(w)
time.sleep(0.5)
print("== when each run of the tests really started and ended (UTC):")
for i, (p, (a, b)) in enumerate(sorted(runs.items(), key=lambda item: item[1][0])):
    label = "control" if i == 0 else f"entry {i}"
    print(f"    {label}: {time.strftime('%H:%M:%S', time.gmtime(a))} to {time.strftime('%H:%M:%S', time.gmtime(b)) if b else '?'} ({(b or a) - a:.1f} s)")
print("== the record: lines of the check, samples with memory, 'this run' lines")
for line in records_since(record, size).splitlines():
    if line[20:23] == " | " and not line[23:].startswith("    "):
        print("    " + line[:110])
    elif " sample: " in line:
        m = re.search(r"memory available (\d+) MB", line)
        print(f"    {line[:20]} sample: memory available {m[1]} MB")
    elif " this run: " in line:
        print("    " + line[:20] + " this run: " + line.split(" this run: ")[1].split(",")[0] + (" ; DOES NOT COUNT: " + line.split("DOES NOT COUNT: ")[1] if "DOES NOT COUNT" in line else " ; not marked"))
new = [d for d, c in check_dirs().items() if d not in before and c >= start - 1]
left = mine_left([str(P / "repo")], new)
print(f"== left: {left or 'none'}; my check directories: {new or 'none'}")
remove_dirs(new)
