"""drive.py NAME WHEN ACTION [options]: start a narrowed part through the unchanged tests/mutation_part.py of my clone,
do ACTION at the moment WHEN, watch what is below the script, and say what is left.  Adapted from the review of 2884f2d.

WHEN    control+S   S seconds after the line of the control is in the record
        line:K+S    S seconds after the K-th line with a verdict (the control is 1)
        worker      as soon as, after the control line, a worker of pytest-xdist lives below the script
        command     as soon as the record has this run's "command:" line
        start+S     S seconds after the script was started
        never       no action: the part runs to its end
ACTION  term-script int-script hup-script kill-script kill-check term-group int-group hup-group kill-group
        term-script-then-group:D[:SIG]   SIGTERM to the script, D seconds later SIG (TERM) to the group
        stop-script:N   SIGSTOP to the script alone, SIGCONT N seconds later
        none
Options --clone repo|repo6   --opt "..." (default --nice -10 --cores 4-7)   --args "..."   --observe S (default 14)
        --no-state   --keep   --no-group (do not start the script in a session of its own)   --py PATH
Environment: NARROW_SLEEP goes through to the narrowed check.
"""
import os, shlex, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import P, PY, R, table, below, kind, check_dirs, verdict_lines, mine_left, remove_dirs, records_since

argv = sys.argv[1:]
def option(name, default=None, flag=False):
    if name in argv:
        i = argv.index(name)
        if flag:
            del argv[i]; return True
        value = argv[i + 1]; del argv[i:i + 2]; return value
    return False if flag else default
clone = option("--clone", "repo")
opt = shlex.split(option("--opt", "--nice -10 --cores 4-7"))
check_args = shlex.split(option("--args", ""))
observe = float(option("--observe", "14"))
no_state = option("--no-state", flag=True)
keep = option("--keep", flag=True)
no_group = option("--no-group", flag=True)
py = option("--py", PY)
name, when, action = argv
SCRIPT = str(P / clone / "tests/mutation_part.py")
record = R / f"{name}.txt"
out = P / "out" / f"{name}-stdout.txt"
t0 = time.time()

def say(text=""):
    print(f"[{time.time() - t0:7.2f}] {text}", flush=True)

dirs_before = check_dirs()
size_before = record.stat().st_size if record.exists() else 0
started_at = time.time()
script = subprocess.Popen([py, SCRIPT, str(record), *opt, "--", *check_args], cwd=P / clone,
                          stdin=subprocess.DEVNULL, stdout=open(out, "w"), stderr=subprocess.STDOUT,
                          start_new_session=not no_group)
say(f"started: {shlex.join([py, SCRIPT, str(record), *opt, '--', *check_args])}")
say(f"script pid {script.pid}{'' if no_group else ' (session and group of its own)'}; NARROW_SLEEP={os.environ.get('NARROW_SLEEP', '')}")

def wait_for(condition, limit=600, step=0.002):
    end = time.time() + limit
    while time.time() < end:
        if script.poll() is not None:
            return False
        if condition():
            return True
        time.sleep(step)
    return False

def my_checkdir():
    found = table()
    for p in below(script.pid, found):
        if p in found and found[p][3] and (Path(found[p][3]).parent / "control").is_dir():
            return str(Path(found[p][3]).parent)
    new = {d for d, c in check_dirs().items() if d not in dirs_before and c >= started_at - 1}
    return sorted(new)[0] if len(new) == 1 else None

reached = True
kind_when, _, extra = when.partition("+")
delay = float(extra or 0)
if kind_when == "control":
    reached = wait_for(lambda: any(" ok        control" in l for l in verdict_lines(records_since(record, size_before))), step=0.05)
elif kind_when.startswith("line:"):
    k = int(kind_when[5:])
    reached = wait_for(lambda: len(verdict_lines(records_since(record, size_before))) >= k, step=0.002)
elif kind_when == "worker":
    reached = wait_for(lambda: any(" ok        control" in l for l in verdict_lines(records_since(record, size_before))), step=0.05)
    def has_worker():
        found = table()
        return any(kind(found[p][2]) == "WORKER" for p in below(script.pid, found) if p in found)
    reached = reached and wait_for(has_worker, step=0.01)
elif kind_when == "command":
    reached = wait_for(lambda: " command: " in records_since(record, size_before), step=0.0005)
elif kind_when in ("start", "never"):
    pass
else:
    raise SystemExit("unknown WHEN")
if not reached:
    say(f"THE MOMENT {when} WAS NOT REACHED (script: {script.poll()})")
if delay and reached:
    time.sleep(delay)

found = table()
mine = sorted(below(script.pid, found))
check = next((p for p in mine if p in found and found[p][0] == script.pid and "mutation_check.py" in found[p][2]), None)
checkdir = my_checkdir()
if kind_when != "never":
    counts = {}
    for p in mine:
        if p in found:
            key = kind(found[p][2]) + (" (zombie)" if found[p][1] == "Z" else "")
            counts[key] = counts.get(key, 0) + 1
    say(f"at the moment {when}: {counts}; the check is {check}; its directory {checkdir}")
snapshot = {p: kind(found[p][2]) for p in mine if p in found}

act, _, parameter = action.partition(":")
acted = time.time()
later = []
def group(sig):
    try:
        os.killpg(script.pid, sig)
    except ProcessLookupError:
        say(f"the group was gone already at the time of {signal.Signals(sig).name}")
def one(pid, sig):
    try:
        os.kill(pid, sig)
    except (ProcessLookupError, TypeError):
        say(f"{pid} was gone already at the time of {signal.Signals(sig).name}")
if act == "term-script": one(script.pid, signal.SIGTERM)
elif act == "int-script": one(script.pid, signal.SIGINT)
elif act == "hup-script": one(script.pid, signal.SIGHUP)
elif act == "kill-script": one(script.pid, signal.SIGKILL)
elif act == "kill-check": one(check, signal.SIGKILL)
elif act == "term-group": group(signal.SIGTERM)
elif act == "int-group": group(signal.SIGINT)
elif act == "hup-group": group(signal.SIGHUP)
elif act == "kill-group": group(signal.SIGKILL)
elif act == "term-script-then-group":
    d, _, s = parameter.partition(":")
    sig = getattr(signal, "SIG" + (s or "TERM"))
    one(script.pid, signal.SIGTERM); later.append((acted + float(d), lambda: group(sig), f"{sig.name} to the group"))
elif act == "stop-script":
    one(script.pid, signal.SIGSTOP); later.append((acted + float(parameter), lambda: one(script.pid, signal.SIGCONT), "SIGCONT to the script"))
    observe = max(observe, float(parameter) + 600)
elif act == "none":
    observe = max(observe, 900)
else:
    raise SystemExit("unknown ACTION")
if act != "none":
    say(f"ACTION {action} at {time.strftime('%H:%M:%S', time.gmtime(acted))}.{int(acted % 1 * 1000):03d} UTC")

last = None
long_action = act in ("stop-script", "none")
ended_at = None
while time.time() - acted < observe:
    for item in list(later):
        if time.time() >= item[0]:
            item[1](); say(item[2]); later.remove(item)
    code = script.poll()
    if code is not None and ended_at is None:
        ended_at = time.time(); say(f"the script ended: {code} ({ended_at - acted:.2f} s after the action)")
    if checkdir is None:
        checkdir = my_checkdir()
    now = table()
    alive = sorted(f"{snapshot[p]}" for p in snapshot if p in now and now[p][1] != "Z" and p != script.pid)
    extra_now = sorted(kind(v[2]) for p, v in now.items() if p not in snapshot and v[1] != "Z" and checkdir and v[3].startswith(checkdir + "/"))
    state = (tuple(alive), tuple(extra_now))
    if not long_action and state != last:
        say(f"alive of those at the moment: {alive or 'none'}; newer processes of my check: {extra_now or 'none'}")
        last = state
    if code is not None and not alive and not extra_now and not later:
        break
    time.sleep(0.05 if not long_action else 0.2)
if script.poll() is None:
    say("THE SCRIPT IS STILL RUNNING at the end of the watch")
if checkdir is None:
    checkdir = my_checkdir()
say(f"my check's directory {checkdir}: {'still there' if checkdir and Path(checkdir).exists() else 'gone'}")
text = records_since(record, size_before)
lines = text.splitlines()
starts = [i for i, l in enumerate(lines) if l in verdict_lines(l)]
say("this run's record, from the last verdict line on (samples left out, states shortened):")
start = 0 if long_action else (max(i for i, l in enumerate(lines) if l[20:23] == " | " and l[23:32].strip() in ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN") and l[32:33] == " ") if verdict_lines(text) else 0)
for l in lines[start:]:
    if l.startswith("    ") and not l.startswith(("    commit", "    git status", "    directories", "    processes", "    python -m pip list: not", "    hidden")) and not (l.strip().split() or ["x"])[0].isdigit():
        continue
    if " sample: " in l and not long_action:
        continue
    print("        " + l[:260])
say("the output of the script, last lines:")
for l in out.read_text(errors="replace").splitlines()[-4:]:
    print("        " + l[:230])
left = mine_left([str(P / clone)], [checkdir] if checkdir else [])
say(f"LEFT (alive processes of mine): {left or 'none'}")
if not no_state and script.poll() is not None:
    done = subprocess.run([py, SCRIPT, str(record), "--state", "after the part was cut off"], cwd=P / clone, capture_output=True, text=True)
    say(f"the --state form afterwards: exit {done.returncode}: {done.stdout.strip()[-200:]}")
    tail = records_since(record, size_before).splitlines()
    at = max((i for i, l in enumerate(tail) if "a state alone" in l), default=None)
    if at is not None:
        for l in tail[at:]:
            if l.startswith(("    directories", "    processes")) or (l.strip().split() or ["x"])[0].isdigit():
                print("        " + l[:230])
if not keep:
    for p, k in left:
        try:
            os.kill(p, signal.SIGKILL)
        except OSError:
            pass
    if script.poll() is None:
        try:
            os.killpg(script.pid, signal.SIGKILL)
        except OSError:
            pass
        say("killed the group of the script")
    try:
        script.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass
    time.sleep(0.3)
    again = mine_left([str(P / clone)], [checkdir] if checkdir else [])
    for p, k in again:
        try:
            os.kill(p, signal.SIGKILL)
        except OSError:
            pass
    if again:
        say(f"killed later: {again}")
    if checkdir and Path(checkdir).exists():
        remove_dirs([checkdir], say)
say(f"done; exit code of the script: {script.poll()}")
