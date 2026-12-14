"""stop.py NAME ACTION [GRACE]: start a narrowed part through the unchanged script in a session of its own, wait until an
entry runs and a worker of pytest-xdist lives, stop it in the given way and say what is left.

ACTION: term-script, kill-script, kill-check, int-script, int-group, hup-script, or term-group-kill (SIGTERM to the
group, SIGKILL to the group GRACE seconds later)."""
import os, shutil, signal, subprocess, sys, time
from pathlib import Path

SP = Path("$SP")
P = SP / "r696/P"
PY = str(SP / "x39/venv/bin/python")
SCRIPT = str(P / "repo/tests/mutation_part.py")
name, action = sys.argv[1], sys.argv[2]
grace = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
record = Path("/root/pytest-waves-review-records/P") / f"{name}.txt"
out = P / "out" / f"{name}-stdout.txt"
t0 = time.time()

def say(text=""):
    print(f"[{time.time() - t0:6.2f}] {text}", flush=True)

def table():
    found = {}
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                fields = (d / "stat").read_text().rsplit(")", 1)[1].split()
                found[int(d.name)] = (int(fields[1]), fields[0], (d / "cmdline").read_bytes().decode(errors="replace").replace("\0", " ").strip())
            except (OSError, IndexError, ValueError):
                pass
    return found

def below(pid, found):
    result, grew = {pid}, True
    while grew:
        more = {c for c, (p, _, _) in found.items() if p in result} - result
        result |= more; grew = bool(more)
    return result

def tmpdir_of(pid):
    try:
        env = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
    except OSError:
        return None
    return next((v[7:].decode() for v in env if v.startswith(b"TMPDIR=")), None)

def kind(command):
    if "mutation_part.py" in command: return "SCRIPT"
    if "mutation_check.py" in command: return "CHECK"
    if "-m pytest" in command: return "RUN OF THE TESTS"
    if "sys.stdin.readline" in command: return "WORKER"
    return "other: " + command[-50:]

environment = {k: v for k, v in os.environ.items()}
environment.setdefault("NARROW_ENTRIES", "4,5,6,7")
script = subprocess.Popen(
    [PY, SCRIPT, str(record), "--nice", "-10", "--cores", "4-7", "--"],
    stdin=subprocess.DEVNULL, stdout=open(out, "w"), stderr=subprocess.STDOUT, start_new_session=True, env=environment,
)
say(f"started the script, pid {script.pid} (session and group of its own); record {record}")
# wait for the control line, then for an entry's run with a worker
deadline = time.time() + 60
while time.time() < deadline and "ok        control" not in (record.read_text() if record.exists() else ""):
    time.sleep(0.2)
wait_more = float(os.environ.get("STOP_AFTER", "3"))
time.sleep(wait_more)
check = worker = None
while time.time() < deadline:
    found = table()
    mine = below(script.pid, found)
    check = next((p for p in mine if "mutation_check.py" in found[p][2]), None)
    worker = next((p for p in mine if "sys.stdin.readline" in found[p][2]), None)
    if check and worker:
        break
    time.sleep(0.02)
found = table()
mine = sorted(below(script.pid, found))
checkdir = None
for p in mine:
    t = tmpdir_of(p)
    if t and t.startswith("/tmp/tmp") and t.endswith("/tmp"):
        checkdir = Path(t).parent
say(f"before the stop: {len(mine)} processes; the check is {check}; its directory {checkdir}")
for p in mine:
    say(f"    {p} ppid {found[p][0]} {found[p][1]} {kind(found[p][2])}")
snapshot = {p: kind(found[p][2]) for p in mine}

if action == "term-script":
    os.kill(script.pid, signal.SIGTERM); say(f"SIGTERM to the script {script.pid}")
elif action == "hup-script":
    os.kill(script.pid, signal.SIGHUP); say(f"SIGHUP to the script {script.pid}")
elif action == "int-script":
    os.kill(script.pid, signal.SIGINT); say(f"SIGINT to the script {script.pid}")
elif action == "int-group":
    os.killpg(script.pid, signal.SIGINT); say(f"SIGINT to the group {script.pid}")
elif action == "kill-script":
    os.kill(script.pid, signal.SIGKILL); say(f"SIGKILL to the script {script.pid}")
elif action == "kill-check":
    os.kill(check, signal.SIGKILL); say(f"SIGKILL to the check {check}")
elif action == "term-group-kill":
    os.killpg(script.pid, signal.SIGTERM); say(f"SIGTERM to the group {script.pid}; SIGKILL to the group follows {grace} s later")
else:
    raise SystemExit("unknown action")
acted = time.time()
killed_group = False
observe = float(os.environ.get("OBSERVE", "14"))
last = None
ended = None
while time.time() - acted < observe:
    if action == "term-group-kill" and not killed_group and time.time() - acted >= grace:
        try:
            os.killpg(script.pid, signal.SIGKILL)
        except ProcessLookupError:
            say("the group was gone already at the time of SIGKILL")
        else:
            say(f"SIGKILL to the group {script.pid}")
        killed_group = True
    code = script.poll()
    if code is not None and ended is None:
        ended = code
        say(f"the script ended: {code}")
    found = table()
    alive = {p: f"{snapshot[p]}{' (zombie)' if found[p][1] == 'Z' else ''}" for p in snapshot if p in found and p != script.pid or (p == script.pid and code is None)}
    extra = {}
    if checkdir:
        for p in found:
            if p not in snapshot:
                t = tmpdir_of(p)
                if t and t.startswith(str(checkdir)):
                    extra[p] = "new " + kind(found[p][2])
    state = (tuple(sorted(alive.items())), tuple(sorted(v for v in extra.values())))
    if state != last:
        say(f"alive of those before the stop: {alive or 'none'}; newer processes of the check: {len(extra)} {sorted(set(extra.values()))}")
        last = state
    if not alive and not extra and code is not None:
        break
    time.sleep(0.05)
say(f"the check's directory {checkdir}: {'still there: ' + ', '.join(sorted(x.name for x in checkdir.iterdir())) if checkdir and checkdir.exists() else 'gone'}")
say("the record, from the last line before the stop:")
lines = record.read_text().splitlines()
start = max(i for i, l in enumerate(lines) if l[21:].startswith(("ok ", "killed", "SURVIVED")))
for l in lines[start:]:
    if not l.startswith("    ") or l.startswith(("    directories", "    processes", "    commit", "    git status")) or l.strip().split()[0].isdigit():
        print("        " + l[:200])
say("the output of the script, last lines:")
for l in out.read_text().splitlines()[-4:]:
    print("        " + l[:200])
say('now: python tests/mutation_part.py RECORD --state "after the part was cut off"')
done = subprocess.run([PY, SCRIPT, str(record), "--state", "after the part was cut off"], capture_output=True, text=True)
lines = record.read_text().splitlines()
start = max(i for i, l in enumerate(lines) if "state after the part was cut off" in l)
show = False
for l in lines[start:]:
    if l.startswith("2026") or l.startswith(("    directories", "    processes")):
        show = l.startswith("    processes")
        print("        " + l[:200])
    elif show:
        print("        " + l[:200])
# what is left a while later, then clean up what is mine
found = table()
left = [p for p in found if (tmpdir_of(p) or "").startswith(str(checkdir) if checkdir else "\0") or (p in snapshot and p != script.pid and found[p][1] != "Z")]
say(f"left at the end, before I clean up: {[(p, kind(found[p][2])) for p in left]}")
for p in left:
    try:
        os.kill(p, signal.SIGKILL)
    except OSError:
        pass
try:
    script.wait(timeout=5)
except subprocess.TimeoutExpired:
    say("THE SCRIPT IS STILL RUNNING; killing it")
    os.killpg(script.pid, signal.SIGKILL)
time.sleep(0.5)
if checkdir and checkdir.exists() and checkdir.parent == Path("/tmp") and checkdir.name.startswith("tmp") and (checkdir / "control").is_dir():
    shutil.rmtree(checkdir, ignore_errors=True)
    say(f"removed {checkdir}")
