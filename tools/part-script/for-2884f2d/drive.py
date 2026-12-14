"""drive.py NAME WHEN ACTION [options]: start a narrowed part through the unchanged tests/mutation_part.py of my clone in a
session of its own, do ACTION at the moment WHEN, watch what is below the script, and say what is left.

WHEN    control+S   S seconds after the line of the control is in the record
        line:K+S    S seconds after the K-th line with a verdict (the control is 1)
        worker      as soon as, after the control line, a worker of pytest-xdist lives below the script
        norun:K     after the K-th verdict line, as soon as the check has no child (between two runs)
        command     as soon as the record has its "command:" line (handlers set, check about to start)
        start+S     S seconds after the script was started
        never       no action: the part runs to its end
ACTION  term-script int-script hup-script kill-script kill-check term-group int-group hup-group kill-group
        term-group-kill:G   SIGTERM to the group, SIGKILL to the group G seconds later
        timeoutlike:G       SIGTERM to the script, SIGTERM to the group at once, SIGKILL to both G seconds later
        term-script-then-group:D[:SIG]   SIGTERM to the script, D seconds later SIG (TERM) to the group
        stop-script:N       SIGSTOP to the script alone, SIGCONT N seconds later
        stop-group:N        SIGSTOP to the group, SIGCONT N seconds later
        none
Options --opt "..."  options of mutation_part.py before the -- (default: --nice -10 --cores 4-7)
        --args "..." arguments of the check after the --
        --observe S  seconds to watch after the action (default 14)
        --no-state   do not run the --state form afterwards
        --keep       do not remove what is left (processes and the check's directory)
Environment: NARROW_ENTRIES, NARROW_TESTS, NARROW_SLEEP, NARROW_LOG go through to the narrowed check.
"""
import os, shlex, shutil, signal, subprocess, sys, time
from pathlib import Path

SP = Path("$SP")
P = SP / "r288/P"
PY = str(SP / "x39/venv/bin/python")
SCRIPT = str(P / "repo/tests/mutation_part.py")
R = Path("/root/pytest-waves-review-records/r288")

argv = sys.argv[1:]
def option(name, default=None, flag=False):
    if name in argv:
        i = argv.index(name)
        if flag:
            del argv[i]; return True
        value = argv[i + 1]; del argv[i:i + 2]; return value
    return False if flag else default
opt = shlex.split(option("--opt", "--nice -10 --cores 4-7"))
check_args = shlex.split(option("--args", ""))
observe = float(option("--observe", "14"))
no_state = option("--no-state", flag=True)
keep = option("--keep", flag=True)
name, when, action = argv
record = R / f"{name}.txt"
out = P / "out" / f"{name}-stdout.txt"
t0 = time.time()

def say(text=""):
    print(f"[{time.time() - t0:7.2f}] {text}", flush=True)

def table():
    found = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                with open(f"/proc/{d}/stat", "rb") as f:
                    fields = f.read().rsplit(b")", 1)[1].split()
                with open(f"/proc/{d}/cmdline", "rb") as f:
                    cmd = f.read().decode(errors="replace").replace("\0", " ").strip()
                found[int(d)] = (int(fields[1]), fields[0].decode(), cmd, int(fields[2]))
            except (OSError, IndexError, ValueError):
                pass
    return found

def below(pid, found):
    result, grew = {pid}, True
    while grew:
        more = {c for c, v in found.items() if v[0] in result} - result
        result |= more; grew = bool(more)
    return result

def tmpdir_of(pid):
    try:
        env = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
    except OSError:
        return None
    return next((v[7:].decode(errors="replace") for v in env if v.startswith(b"TMPDIR=")), None)

def kind(command):
    if "mutation_part.py" in command: return "SCRIPT"
    if "mutation_check.py" in command: return "CHECK"
    if "-m pytest" in command: return "RUN"
    if "sys.stdin.readline" in command or "execnet" in command: return "WORKER"
    if not command: return "(no command line)"
    return "other: " + command[-60:]

def verdict_lines():
    try:
        text = record.read_text(errors="replace")
    except OSError:
        return []
    return [l for l in text.splitlines() if l[21:30].strip() in ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN") and l[30:31] == " "]

size_before = record.stat().st_size if record.exists() else 0
script = subprocess.Popen(
    [PY, SCRIPT, str(record), *opt, "--", *check_args],
    stdin=subprocess.DEVNULL, stdout=open(out, "w"), stderr=subprocess.STDOUT, start_new_session=True,
)
say(f"started: {shlex.join([PY, SCRIPT, str(record), *opt, '--', *check_args])}")
say(f"script pid {script.pid} (session and group of its own); NARROW_*: " + ", ".join(f"{k}={v}" for k, v in sorted(os.environ.items()) if k.startswith("NARROW")))

def wait_for(condition, limit=300, step=0.002):
    end = time.time() + limit
    while time.time() < end:
        if script.poll() is not None:
            return False
        if condition():
            return True
        time.sleep(step)
    return False

def new_text():
    try:
        with open(record, "rb") as f:
            f.seek(size_before); return f.read().decode(errors="replace")
    except OSError:
        return ""

reached = True
kind_when, _, extra = when.partition("+")
delay = float(extra or 0)
if kind_when == "control":
    reached = wait_for(lambda: " ok        control" in new_text(), step=0.05)
elif kind_when.startswith("line:"):
    k = int(kind_when[5:]); base = len(verdict_lines())
    # count only this run's lines
    def lines_now():
        return [l for l in new_text().splitlines() if l[21:30].strip() in ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN") and l[30:31] == " "]
    reached = wait_for(lambda: len(lines_now()) >= k, step=0.002)
elif kind_when == "worker":
    reached = wait_for(lambda: " ok        control" in new_text(), step=0.05)
    def has_worker():
        found = table()
        return any(kind(found[p][2]) == "WORKER" for p in below(script.pid, found) if p in found)
    reached = reached and wait_for(has_worker, step=0.01)
elif kind_when.startswith("norun:"):
    k = int(kind_when[6:])
    def lines_now():
        return [l for l in new_text().splitlines() if l[21:30].strip() in ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN") and l[30:31] == " "]
    reached = wait_for(lambda: len(lines_now()) >= k, step=0.001)
    def no_run():
        found = table()
        check = next((p for p, v in found.items() if v[0] == script.pid and "mutation_check.py" in v[2]), None)
        return check is not None and not any(v[0] == check for v in found.values())
    reached = reached and wait_for(no_run, step=0.001)
elif kind_when == "command":
    reached = wait_for(lambda: " command: " in new_text(), step=0.0005)
elif kind_when == "start":
    pass
elif kind_when == "never":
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
checkdir = None
for p in mine:
    t = tmpdir_of(p)
    if t and t.endswith("/tmp") and (Path(t).parent / "control").is_dir():
        checkdir = Path(t).parent
if checkdir is None:  # the check has no run at this moment: find its directory among those with control/
    for d in sorted(Path("/tmp").glob("*/control"), key=lambda path: path.stat().st_mtime, reverse=True):
        checkdir = d.parent; break
if kind_when != "never":
    say(f"at the moment {when}: {len(mine)} processes below and with the script; the check is {check}; its directory {checkdir}")
    counts = {}
    for p in mine:
        if p in found:
            key = kind(found[p][2]) + (" (zombie)" if found[p][1] == "Z" else "")
            counts[key] = counts.get(key, 0) + 1
    say(f"    {counts}")
    shown = set()
    for p in mine:
        try:
            nice = Path(f"/proc/{p}/stat").read_text().rsplit(")", 1)[1].split()[16]
            cores = next(l.split()[1] for l in Path(f"/proc/{p}/status").read_text().splitlines() if l.startswith("Cpus_allowed_list"))
            threads = len(list(Path(f"/proc/{p}/task").iterdir()))
            tn = sorted({Path(f"/proc/{p}/task/{t.name}/stat").read_text().rsplit(")", 1)[1].split()[16] for t in Path(f"/proc/{p}/task").iterdir()})
            key = (kind(found[p][2]), nice, cores, tuple(tn))
            if key not in shown:
                shown.add(key); say(f"    {kind(found[p][2])}: niceness {nice}, cores {cores}, niceness of its {threads} threads {tn}")
        except (OSError, IndexError, StopIteration):
            pass
snapshot = {p: kind(found[p][2]) for p in mine if p in found}

act, _, parameter = action.partition(":")
acted = time.time()
later = []  # (time, callable, text)
def group(sig):
    try:
        os.killpg(script.pid, sig)
    except ProcessLookupError:
        say(f"the group was gone already at the time of {signal.Signals(sig).name}")
def one(pid, sig):
    try:
        os.kill(pid, sig)
    except ProcessLookupError:
        say(f"{pid} was gone already at the time of {signal.Signals(sig).name}")
if act == "term-script": one(script.pid, signal.SIGTERM)
elif act == "int-script": one(script.pid, signal.SIGINT)
elif act == "hup-script": one(script.pid, signal.SIGHUP)
elif act == "kill-script": one(script.pid, signal.SIGKILL)
elif act == "kill-check": one(check, signal.SIGKILL)
elif act == "term-check": one(check, signal.SIGTERM)
elif act == "kill-check-term-script":
    one(check, signal.SIGKILL); one(script.pid, signal.SIGTERM)
elif act == "int-script-twice":
    one(script.pid, signal.SIGINT); later.append((acted + float(parameter), lambda: one(script.pid, signal.SIGINT), "SIGINT to the script again"))
elif act == "term-group": group(signal.SIGTERM)
elif act == "int-group": group(signal.SIGINT)
elif act == "hup-group": group(signal.SIGHUP)
elif act == "kill-group": group(signal.SIGKILL)
elif act == "term-group-kill":
    group(signal.SIGTERM); later.append((acted + float(parameter), lambda: group(signal.SIGKILL), "SIGKILL to the group"))
elif act == "timeoutlike":
    one(script.pid, signal.SIGTERM); group(signal.SIGTERM)
    later.append((acted + float(parameter), lambda: (one(script.pid, signal.SIGKILL), group(signal.SIGKILL)), "SIGKILL to the script and to the group"))
elif act == "term-script-then-group":
    d, _, s = parameter.partition(":")
    sig = getattr(signal, "SIG" + (s or "TERM"))
    one(script.pid, signal.SIGTERM); later.append((acted + float(d), lambda: group(sig), f"{sig.name} to the group"))
elif act == "int-group-twice":
    group(signal.SIGINT); later.append((acted + float(parameter), lambda: group(signal.SIGINT), "SIGINT to the group again"))
elif act == "stop-script":
    one(script.pid, signal.SIGSTOP); later.append((acted + float(parameter), lambda: one(script.pid, signal.SIGCONT), "SIGCONT to the script"))
    observe = max(observe, float(parameter) + 600)
elif act == "stop-group":
    group(signal.SIGSTOP); later.append((acted + float(parameter), lambda: group(signal.SIGCONT), "SIGCONT to the group"))
    observe = max(observe, float(parameter) + 600)
elif act == "none":
    observe = max(observe, 900)
else:
    raise SystemExit("unknown ACTION")
if act != "none":
    say(f"ACTION {action} at {time.strftime('%H:%M:%S', time.gmtime(acted))}.{int(acted % 1 * 1000):03d} UTC")

last = None
ended = None
census_last = [-1]
most_zombies = 0
most_below = 0
zombie_kinds = {}
seen_kind = dict(snapshot)
long_action = act in ("stop-script", "stop-group", "none")
while time.time() - acted < observe:
    for item in list(later):
        if time.time() >= item[0]:
            item[1](); say(item[2]); later.remove(item)
    code = script.poll()
    if code is not None and ended is None:
        ended = code
        say(f"the script ended: {code}")
    found = table()
    under = below(script.pid, found) - {script.pid} if script.pid in found else set()
    for p in under:
        if p in found and found[p][1] != "Z" and found[p][2]:
            seen_kind[p] = kind(found[p][2])
    zombies = [p for p in under if p in found and found[p][0] == script.pid and found[p][1] == "Z"]
    if len(zombies) > most_zombies:
        most_zombies = len(zombies)
        zombie_kinds = {}
        for p in zombies:
            key = seen_kind.get(p, "never seen alive")
            zombie_kinds[key] = zombie_kinds.get(key, 0) + 1
    most_below = max(most_below, len(under))
    if len(zombies) != census_last[0]:
        census_last[0] = len(zombies)
        with open(P / "out" / f"{name}-census.log", "a") as census:
            alive_now = {}
            for q in under:
                if q in found and found[q][1] != "Z":
                    key = kind(found[q][2]) + ("" if found[q][0] != script.pid else " (child of the script)")
                    alive_now[key] = alive_now.get(key, 0) + 1
            census.write(f"{time.strftime('%H:%M:%S', time.gmtime())} zombie children of the script: {len(zombies)}; alive below it: {alive_now}\n")
    if not long_action:
        alive = {p: f"{snapshot[p]}{' (zombie)' if found[p][1] == 'Z' else ''}" for p in snapshot if (p in found and p != script.pid) or (p == script.pid and code is None)}
        extra_now = {}
        if checkdir:
            for p in found:
                if p not in snapshot and found[p][1] != "Z":
                    t = tmpdir_of(p)
                    if t and t.startswith(str(checkdir)):
                        extra_now[p] = "new " + kind(found[p][2])
        state = (tuple(sorted(alive.values())), tuple(sorted(extra_now.values())))
        if state != last:
            summary = {}
            for v in alive.values():
                summary[v] = summary.get(v, 0) + 1
            say(f"alive of those at the moment: {summary or 'none'}; newer processes of the check: {len(extra_now)} {sorted(set(extra_now.values()))}")
            last = state
        if not alive and not extra_now and code is not None and not later:
            break
    elif code is not None and not later:
        break
    time.sleep(0.05 if not long_action else 0.2)
say(f"most zombies that were children of the script at one time: {most_zombies} {zombie_kinds}; most processes below it: {most_below}")
if script.poll() is None:
    say("THE SCRIPT IS STILL RUNNING at the end of the watch")
say(f"the check's directory {checkdir}: {'still there: ' + ', '.join(sorted(x.name for x in checkdir.iterdir())) if checkdir and checkdir.exists() else 'gone'}")
say("the record, from the last verdict line before the action (state lines cut):")
lines = new_text().splitlines()
starts = [i for i, l in enumerate(lines) if l[21:30].strip() in ("ok", "FAILED", "killed", "SURVIVED", "STALE", "BROKEN") and l[30:31] == " "]
start = starts[-1] if starts else 0
if long_action:
    start = 0
for l in lines[start:]:
    if not l.startswith("    ") or l.startswith(("    directories", "    processes", "    commit", "    git status", "    started", "    variables", "    niceness")) or (l.strip().split() or ["x"])[0].isdigit():
        if " sample: " in l and not long_action:
            continue
        print("        " + l[:330])
say("the output of the script, last lines:")
for l in out.read_text(errors="replace").splitlines()[-5:]:
    print("        " + l[:230])
# what is left
found = table()
left = [p for p in found if found[p][1] != "Z" and ((tmpdir_of(p) or "").startswith(str(checkdir) + "/") if checkdir else False)]
left += [p for p in snapshot if p in found and p != script.pid and found[p][1] != "Z" and p not in left]
say(f"LEFT (alive processes of the part): {[(p, kind(found[p][2])) for p in left] or 'none'}")
if not no_state and script.poll() is not None:
    done = subprocess.run([PY, SCRIPT, str(record), "--state", "after the part was cut off"], capture_output=True, text=True)
    lines = new_text().splitlines()
    start = max(i for i, l in enumerate(lines) if "state after the part was cut off" in l)
    show = False
    say("the --state form afterwards says:")
    for l in lines[start:]:
        if l.startswith("2026") or l.startswith(("    directories", "    processes")):
            show = l.startswith("    processes")
            print("        " + l[:230])
        elif show:
            print("        " + l[:230])
if not keep:
    for p in left:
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
    found = table()
    again = [p for p in found if found[p][1] != "Z" and ((tmpdir_of(p) or "").startswith(str(checkdir) + "/") if checkdir else False)]
    for p in again:
        try:
            os.kill(p, signal.SIGKILL)
        except OSError:
            pass
    if again:
        say(f"killed later: {again}")
    if checkdir and checkdir.exists() and checkdir.parent == Path("/tmp") and checkdir.name.startswith("tmp") and (checkdir / "control").is_dir():
        shutil.rmtree(checkdir, ignore_errors=True)
        say(f"removed {checkdir}")
    elif checkdir and checkdir.exists():
        say(f"NOT removed (no control/ in it?): {checkdir}: {sorted(x.name for x in checkdir.iterdir())}")
say(f"done; exit code of the script: {script.poll()}")
