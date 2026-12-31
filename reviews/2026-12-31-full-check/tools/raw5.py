"""The reviewer's own reader of the records of a full check on several machines (form 4 of the record).

It shares no code with tests/mutation_records.py and does not apply its rules one by one.  It knows one picture only,
that of a part without any trouble, and prints every deviation from it; what a deviation means is judged by hand.  It
works out anew, from the samples, what the "this run" lines and the marks say, and from the list which entries each
part holds.

    python3 -I raw5.py CLONE COMMIT TESTS OUT DIRECTORY ...

CLONE     a checkout of the commit of the check, whose list is read with ast (nothing of it is imported)
COMMIT    the full hash of that commit
TESTS     the number of tests of the suite
OUT       a directory for rows.json, singles.txt and few.txt
DIRECTORY the records of one machine, named after it: pc, board-1, ...
"""
import ast, collections, datetime, json, re, shlex, statistics, sys
from pathlib import Path

CLONE, COMMIT, TESTS, OUT = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
PLACES = [Path(argument) for argument in sys.argv[5:]]
NAMES = {"pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml", "pyproject.toml", "tox.ini", "setup.cfg", "setup.py"}
FIVE = {
    "tests/test_registration.py::test_plugin_can_be_blocked_by_its_name",
    "tests/test_node_ids.py::test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error[sequential]",
    "tests/test_node_ids.py::test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error[parallel]",
    "tests/test_node_ids.py::test_file_that_lf_skips_counts[sequential]",
    "tests/test_node_ids.py::test_file_that_lf_skips_counts[parallel]",
}
CORES = {"pc": ("16-31", "8", ",".join(map(str, range(16, 32)))), "board": ("0-7", "4", ",".join(map(str, range(8))))}

odd = []


def note(where, what, detail=""):
    odd.append((where, what, str(detail)[:400]))


def list_of(path):
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        if any(getattr(target, "id", None) == "MUTATIONS" for target in targets):
            return [ast.literal_eval(e.elts[0] if isinstance(e, ast.Tuple) else e.args[0]) for e in node.value.elts]
    raise SystemExit("no list MUTATIONS")


entries = list_of(CLONE / "tests" / "mutation_check.py")
if len(set(entries)) != len(entries):
    raise SystemExit("a name stands twice in the list")
number = {name: i for i, name in enumerate(entries, 1)}

STAMP = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) (.*)$", re.S)
SAMPLE = re.compile(
    r"sample: load (\d+\.\d\d), waited for a processor (\d+\.\d) s, memory available (\d+) MB, out-of-memory kills (\d+), "
    r"temporary directory (\d+) MB free, configuration files: (.+)$")
THIS = re.compile(
    r"this run: (\d+) s, (\d+) samples at most (\d+\.\d) s apart, load at most (\d+\.\d\d), waited for a processor "
    r"(-?\d+\.\d) s, memory available at least (\d+) MB, out-of-memory kills (-?\d+), temporary directory at least (\d+) MB "
    r"free, configuration files: ([^;]+)(; DOES NOT COUNT: .*)?$")
ENTRY = re.compile(r"(killed|SURVIVED|STALE|BROKEN) +(.*)$", re.S)


def seconds(stamp):
    return datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()


def read(path):
    """The runs of a record: each a list of (kind, time, value), in the order of the lines."""
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        note(path, "not UTF-8", error)
        text = raw.decode("utf-8", "replace")
    if re.search(r"[\x00-\x09\x0b-\x1f\x7f\x85\u2028\u2029\ufffd]", text):
        note(path, "a control or a replaced character")
    if not text.endswith("\n"):
        note(path, "the last line has no end", text[-200:])
    if "<<the line was cut here>>" in text:
        note(path, "a line that was cut")
    runs, state = [], None
    for at, line in enumerate(text.split("\n")[:-1] if text.endswith("\n") else text.split("\n"), 1):
        found = STAMP.match(line)
        if not found:
            if state is not None and line.startswith("    "):
                state.append(line[4:])
            else:
                note(path, f"line {at} has no time", line)
            continue
        state = None
        stamp, rest = found[1], found[2]
        if rest.startswith("tests/mutation_part.py, form "):
            runs.append([("head", stamp, rest)])
            continue
        if not runs:
            note(path, f"line {at} stands before the first command line", line)
            runs.append([])
        run = runs[-1]
        if rest.startswith("state "):
            state = []
            run.append(("state", stamp, (rest, state)))
        elif rest.startswith("| "):
            run.append(("check", stamp, rest[2:]))
        elif rest.startswith("sample: "):
            found = SAMPLE.match(rest)
            if not found:
                note(path, f"line {at} is no sample as it is written", line)
            else:
                run.append(("sample", stamp, found.groups()))
        elif rest.startswith("this run: "):
            found = THIS.match(rest)
            if not found:
                note(path, f"line {at} is no line 'this run' as it is written", line)
            else:
                run.append(("this", stamp, found.groups()))
        elif rest.startswith("command: "):
            run.append(("command", stamp, rest[9:]))
        elif rest.startswith("exit code: "):
            run.append(("code", stamp, rest[11:]))
        else:
            run.append(("other", stamp, rest))
            note(path, f"line {at} is a line of another kind", line)
    return runs


def facts(where, label, lines):
    """The state as keys and values; what stands on more lines is joined."""
    keys = [
        "commit:", "git status --porcelain --untracked-files=all:", "hidden from git status", "python:", "python -m pip list:",
        "variables", "niceness:", "started with --start-anyway:", "temporary directory:",
        "files that pytest would read as its configuration, there and above:", "df -h ", "out-of-memory kills (oom_kill in /proc/vmstat):",
        "directories of a check in the temporary directory:", "processes of a check, of its runs or of tests/mutation_part.py:"]
    if label != "state before":
        keys.remove("niceness:"), keys.remove("started with --start-anyway:")
    found, order = {}, []
    for line in lines:
        key = next((k for k in keys if line.startswith(k)), None)
        if key is not None and key not in found:
            found[key] = line[len(key):]
            order.append(key)
        elif order:
            found[order[-1]] += "\n" + line
        else:
            note(where, f"{label}: a line before the first key", line)
    if order != keys:
        note(where, f"{label}: the keys are not those of a state", [k for k in keys if k not in order] or order)
    return found


rows, runs_seen, measure, spans = [], [], None, collections.defaultdict(list)
not_again = []
for place in PLACES:
    machine = place.name
    kind = "pc" if machine == "pc" else "board"
    files = sorted(p for p in place.iterdir() if p.is_file())
    if not files:
        note(place, "no record")
    for path in files:
        for index, run in enumerate(read(path)):
            where = f"{machine}/{path.name}" + (f" run {index + 1}" if index else "")
            kinds = [k for k, _, _ in run]
            if index:
                note(where, "a further run in the same record")
            if not run or kinds[0] != "head":
                continue
            head = run[0][2]
            found = re.match(r"tests/mutation_part\.py, form 4, (a part|a state alone): (.*)$", head)
            if not found or found[1] != "a part":
                note(where, "no part", head)
                continue
            words = shlex.split(found[2])
            stamps = [seconds(t) for _, t, _ in run]
            if any(b < a - 1.01 for a, b in zip(stamps, stamps[1:])):
                note(where, "the times go back", [run[i + 1][1] for i, (a, b) in enumerate(zip(stamps, stamps[1:])) if b < a - 1.01][:5])

            # The command: the Python of the environment, the record, the options, the part.
            cores, workers, listed = CORES[kind]
            try:
                python, script, record = words[:3]
                split = words.index("--")
                options, arguments = words[3:split], words[split + 1:]
            except ValueError:
                note(where, "a command line of another form", words)
                continue
            environment = Path(python).parent.parent
            old = environment.name == "env-xdist-3.8.0"
            if script != "tests/mutation_part.py" or Path(record).name != path.name.split("~")[0] or environment.name not in ("env", "env-xdist-3.8.0"):
                note(where, "the Python, the script or the record of the command", words[:3])
            if options != ["--nice", "-10", "--cores", cores]:
                note(where, "the options", options)
            asked = re.fullmatch(rf"--workers {workers} --part (\d+)/(\d+)", shlex.join(arguments[:4]))
            if not asked:
                note(where, "the arguments of the check", arguments)
                continue
            part, parts, by_name = int(asked[1]), int(asked[2]), arguments[4:]
            if not by_name and path.name.split("~")[0] != f"part-{part:03}-of-{parts}.txt":
                note(where, "the name of the record is not that of its part", (part, parts))

            # The order of a part: command line, state before, command, samples and lines of the check, exit code, state after.
            firm = [k for k in kinds if k not in ("sample", "this", "check")]
            if firm != ["head", "state", "command", "code", "state"]:
                note(where, "the order of the lines", firm)
            states = [(t, v[0], facts(where, v[0], v[1])) for k, t, v in run if k == "state"]
            if [label for _, label, _ in states] != ["state before", "state after"]:
                note(where, "the states", [label for _, label, _ in states])
            for _, label, state in states:
                expected = {
                    "commit:": f" {COMMIT}", "git status --porcelain --untracked-files=all:": " empty",
                    "python:": f" {python} 3.15.3", "temporary directory:": " /tmp",
                    "files that pytest would read as its configuration, there and above:": " none",
                    "directories of a check in the temporary directory:": " none",
                    "processes of a check, of its runs or of tests/mutation_part.py:": " none",
                }
                if label == "state before":
                    expected |= {"niceness:": f" -10; cores: {listed}", "started with --start-anyway:": " no"}
                for key, value in expected.items():
                    if state.get(key) != value:
                        note(where, f"{label}: {key}", state.get(key))
                if not (state.get("hidden from git status") or "").endswith("src/pytest_waves.egg-info/): none"):
                    note(where, f"{label}: files hidden from git status", state.get("hidden from git status"))
                packages = state.get("python -m pip list:")
                if measure is None and not old:
                    measure = packages
                wanted = measure if not old or measure is None else re.sub(r"(?m)^(pytest-xdist +)\S+", r"\g<1>3.8.0", measure)
                if packages != wanted:
                    note(where, f"{label}: pip list", packages)
            if len(states) == 2:
                for key in states[1][2]:
                    if key != "df -h " and states[0][2].get(key) != states[1][2][key]:
                        note(where, f"the states differ in {key}", (states[0][2].get(key), states[1][2][key]))
            command = [v for k, _, v in run if k == "command"]
            clone = environment.parent / "clone"
            if command != [shlex.join([python, str(clone / "tests" / "mutation_check.py"), *arguments])]:
                note(where, "the command of the check", command)
            codes = [v for k, _, v in run if k == "code"]
            if codes != ["0"]:
                note(where, "the exit code", codes)

            # What the part has to hold.
            if by_name:
                chosen = [n for n in entries if any(word in n for word in by_name)]
            else:
                chosen = entries
            first, last = (part - 1) * len(chosen) // parts, part * len(chosen) // parts
            wanted = chosen[first:last]
            printed = [(i, t, v) for i, (k, t, v) in enumerate(run) if k == "check"]
            opening = f"part {part}/{parts}: entries {first + 1} to {last} of the {len(chosen)} selected"
            if not printed or printed[0][2] != opening:
                note(where, "the first line of the check", printed[:1])

            # The lines of the check one after another, with the window of samples of each run of the tests.
            window, previous_time, control, mine, tally, pending_not_again, now = [], None, None, [], None, None, None
            closed = []  # (what, samples, time, previous time) of the control and of each entry, in order
            awaiting = None
            for i, (k, t, v) in enumerate(run):
                if k == "sample":
                    values = (seconds(t), float(v[0]), float(v[1]), int(v[2]), int(v[3]), int(v[4]), v[5])
                    window.append(values)
                    if awaiting is not None:
                        awaiting["samples"], window = window, [values]
                        awaiting = None
                elif k == "check":
                    if v.startswith("part "):
                        if v != opening:
                            note(where, "a second first line", v)
                        continue
                    found = re.match(r"(ok|FAILED) +control \(no change\)", v)
                    if found:
                        if control is not None:
                            note(where, "a second control")
                        control = dict(time=t, text=v, tests=[], kind="control")
                        awaiting = now = control
                        closed.append(control)
                        if v != f"ok        control (no change): {TESTS} tests passed":
                            note(where, "the control", v)
                        continue
                    if v.startswith("not again: "):
                        pending_not_again = v
                        not_again.append((where, t, v))
                        note(where, "a line 'not again'", v)
                        continue
                    found = ENTRY.match(v)
                    if found:
                        body = found[2]
                        name = wanted[len(mine)] if len(mine) < len(wanted) else None
                        if name is None or not body.startswith(name + ": "):
                            note(where, "an entry that does not stand here in the list", body)
                            name = next((n for n in sorted(entries, key=len, reverse=True) if body.startswith(n + ": ")), body)
                        detail = body[len(name) + 2:]
                        failed = re.fullmatch(r"tests failed: (\d+)", detail)
                        row = dict(
                            machine=machine, record=path.name, run=index, xdist="3.8.0" if old else "3.9.0", by_name=bool(by_name),
                            number=number.get(name), name=name, verdict=found[1], failed=int(failed[1]) if failed else None,
                            detail=detail, time=t, tests=[], more=False, not_again=pending_not_again, kind="entry")
                        if control is None:
                            note(where, "an entry before the control", body)
                        if found[1] != "killed" or not failed or int(failed[1]) < 1:
                            note(where, f"the verdict {found[1]}", body)
                        if pending_not_again is not None and not pending_not_again.startswith(f"not again: {name}: "):
                            note(where, "a line 'not again' of another entry", (pending_not_again, name))
                        pending_not_again = None
                        mine.append(row)
                        closed.append(row)
                        awaiting = now = row
                        continue
                    if v.startswith(" " * 12) and now is not None and now["kind"] == "entry":
                        if v == " " * 12 + "...":
                            now["more"] = True
                        else:
                            now["tests"].append(v[12:])
                        continue
                    if re.fullmatch(r"\d+ killed, \d+ SURVIVED, \d+ STALE, \d+ BROKEN", v):
                        tally = v
                        continue
                    note(where, "output of the check of another kind", v)
                elif k == "this":
                    if now is None or "this" in now:
                        note(where, "a line 'this run' that belongs to none", v)
                    else:
                        now["this"], now["this_time"] = v, t
            if [row["name"] for row in mine] != wanted:
                note(where, "the entries are not those of the part", f"{len(mine)} of {len(wanted)}")
            count = collections.Counter(row["verdict"] for row in mine)
            if tally != ", ".join(f"{count[v]} {v}" for v in ("killed", "SURVIVED", "STALE", "BROKEN")):
                note(where, "the tally", (tally, dict(count)))
            if control is None:
                note(where, "no control")

            # The count of the out-of-memory kills only grows, and stays what it was before the part.
            counts = {v[3] for k, _, v in run if k == "sample"}
            if states and counts != {states[0][2].get("out-of-memory kills (oom_kill in /proc/vmstat):", "").strip()}:
                note(where, "the out-of-memory kills of the samples", sorted(counts))

            # Each run of the tests: the samples, worked out anew, against the line "this run".
            before = None
            for item in closed:
                name = item.get("name", "the control")
                if item["kind"] == "entry":
                    shown, n = item["tests"], item["failed"] or 0
                    if len(shown) != min(n, 4) or item["more"] != (n > 4) or len(set(shown)) != len(shown):
                        note(where, "the failing tests that are listed", (name, n, shown, item["more"]))
                    for test in shown:
                        if not re.match(r"tests/test_\w+\.py::test_\w+", test):
                            note(where, "a failing test of another form", (name, test))
                samples, this = item.pop("samples", None), item.get("this")
                if samples is None or this is None:
                    note(where, "no samples or no line 'this run'", name)
                    before = item
                    continue
                took, n, gap, load, waited, memory, kills, space, files_, mark = this
                spans_ = [b[0] - a[0] for a, b in zip(samples, samples[1:])]
                again = dict(
                    n=len(samples), load=max(s[1] for s in samples), memory=min(s[3] for s in samples),
                    kills=samples[-1][4] - samples[0][4], space=min(s[5] for s in samples),
                    files=sorted({f for s in samples for f in s[6].split(", ") if f != "none"}))
                said = dict(n=int(n), load=float(load), memory=int(memory), kills=int(kills), space=int(space),
                            files=[] if files_ == "none" else files_.split(", "))
                if again != said:
                    note(where, "the line 'this run' does not agree with its samples", (name, again, said))
                if abs(int(took) - (samples[-1][0] - samples[0][0])) > 2 or abs(float(gap) - max(spans_, default=0)) > 1.6:
                    note(where, "the seconds of the line 'this run'", (name, took, samples[-1][0] - samples[0][0], gap, max(spans_, default=0)))
                if abs(float(waited) - (samples[-1][2] - samples[0][2])) > 0.11:
                    note(where, "the wait of the line 'this run'", (name, waited, samples[-1][2] - samples[0][2]))
                if before is not None and abs(int(took) - (seconds(item["time"]) - seconds(before["time"]))) > 3:
                    note(where, "the seconds from line to line", (name, took, seconds(item["time"]) - seconds(before["time"])))
                reasons = [again["files"] and "a file", again["space"] < 500 and "space", again["memory"] < 1024 and "memory",
                           again["kills"] > 0 and "a kill", again["load"] >= 16 and "the load", max(spans_, default=0) > 60 and "a gap"]
                reasons = [r for r in reasons if r]
                if bool(reasons) != bool(mark):
                    note(where, "a mark that the samples do not give, or none where they do", (name, reasons, mark))
                if mark:
                    note(where, "DOES NOT COUNT", (name, mark))
                item.update(seconds=int(took), gap=float(gap), load=again["load"], waited=float(waited), memory=again["memory"],
                            space=again["space"], samples=again["n"], mark=mark)
                before = item
            for item in closed:
                item.pop("this", None), item.pop("this_time", None)
            for row in mine:
                row["control"] = control.get("seconds") if control else None
            rows += mine
            run_ = dict(where=where, machine=machine, part=part, parts=parts, by_name=by_name, xdist="3.8.0" if old else "3.9.0",
                        start=run[0][1], end=run[-1][1], entries=len(mine), control=control and control.get("seconds"),
                        control_load=control and control.get("load"))
            runs_seen.append(run_)
            spans[machine].append((seconds(run[0][1]), seconds(run[-1][1]), where))

# Over all machines.
whole = [r for r in runs_seen if not r["by_name"] and r["xdist"] == "3.9.0"]
numbers = {r["parts"] for r in whole}
if len(numbers) != 1:
    note("all", "the number of parts", numbers)
for parts in numbers:
    held = collections.Counter(r["part"] for r in whole if r["parts"] == parts)
    missing = [k for k in range(1, parts + 1) if k not in held]
    if missing:
        note("all", f"parts without a record: {len(missing)}", missing)
    if any(n > 1 for n in held.values()):
        note("all", "parts with more than one run", [k for k, n in held.items() if n > 1])
in_parts = collections.Counter(row["name"] for row in rows if not row["by_name"] and row["xdist"] == "3.9.0")
if [n for n in entries if in_parts[n] != 1]:
    note("all", "entries that the parts do not hold exactly once", len([n for n in entries if in_parts[n] != 1]))
if [n for n in in_parts if n not in number]:
    note("all", "names that the list lacks", [n for n in in_parts if n not in number])
if len({r["end"][:4] for r in runs_seen}) > 2:
    note("all", "the years")
for machine, spans_ in spans.items():
    spans_.sort()
    for a, b in zip(spans_, spans_[1:]):
        if b[0] < a[1]:
            note(machine, "two runs at the same time", (a[2], b[2]))
        if b[0] - a[1] > 60:
            note(machine, f"{b[0] - a[1]:.0f} s between two runs", (a[2], b[2]))

# Two rules that send an entry back although nothing is marked.
shortest = {m: min((r["control"] for r in runs_seen if r["machine"] == m and r["control"] and r["xdist"] == "3.9.0"), default=None) for m in spans}
for row in rows:
    where = f"{row['machine']}/{row['record']}"
    if row["failed"] is not None and row["failed"] <= 5 and row["tests"] and set(row["tests"]) <= FIVE:
        note(where, "the rule of the five tests", (row["name"], row["tests"]))
    if row.get("seconds") and shortest[row["machine"]] and row["seconds"] > 2 * shortest[row["machine"]]:
        rule = "" if (row["failed"] or 0) * 10 <= TESTS and not row["not_again"] else " (more than a tenth of the tests fail, or 'not again')"
        note(where, "more than twice as long as the shortest control" + rule, (row["name"], row["seconds"], shortest[row["machine"]], row["failed"]))

print(f"{len(entries)} entries in the list; {len(runs_seen)} runs of a part or by name, {len(rows)} lines of entries")
print("verdicts:", dict(collections.Counter((row["xdist"], "by name" if row["by_name"] else "in a part", row["verdict"]) for row in rows)))
print(f"entries once in the parts: {sum(in_parts[n] == 1 for n in entries)} of {len(entries)}")
for machine in spans:
    of = [r for r in runs_seen if r["machine"] == machine]
    mine = [row for row in rows if row["machine"] == machine and row.get("seconds") is not None]
    begin, end = min(s[0] for s in spans[machine]), max(s[1] for s in spans[machine])
    took = [row["seconds"] for row in mine]
    controls = [r["control"] for r in of if r["control"]]
    if not mine or not controls:
        continue
    print(
        f"{machine}: {len(of)} runs, {len(mine)} entries, {min(r['start'] for r in of)} to {max(r['end'] for r in of)}, "
        f"{(end - begin) / 3600:.2f} h; control {min(controls)} to {max(controls)} s; an entry {min(took)} to {max(took)} s, "
        f"half of them below {statistics.median(took):.0f}; load at most {max(row['load'] for row in mine)}, waited at most "
        f"{max(row['waited'] for row in mine)} s, memory at least {min(row['memory'] for row in mine)} MB, /tmp at least "
        f"{min(row['space'] for row in mine)} MB, gap at most {max(row['gap'] for row in mine)} s")
counted = [row for row in rows if not row["by_name"] and row["xdist"] == "3.9.0" and row["verdict"] == "killed" and row["failed"]]
few = collections.Counter(row["failed"] for row in counted)
print("entries by the number of failing tests, 1 to 10:", [few[k] for k in range(1, 11)], "; more than a tenth of the tests:", sum(row["failed"] * 10 > TESTS for row in counted))
print(f"lines 'not again': {len(not_again)}")
print(f"\ndeviations: {len(odd)}")
grouped = collections.defaultdict(list)
for where, what, detail in odd:
    grouped[re.sub(r"\d+", "N", what)].append((where, what, detail))
for what, items in grouped.items():
    print(f"  {len(items)} x {items[0][1]}")
    for where, _, detail in items[:12]:
        print(f"      {where}: {detail}")
    if len(items) > 12:
        print(f"      ... and {len(items) - 12} more")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "rows.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
(OUT / "odd.json").write_text(json.dumps([(str(a), b, c) for a, b, c in odd], indent=1), encoding="utf-8")
(OUT / "singles.txt").write_text("".join(f"{row['number']}\t{row['name']}\t{row['tests'][0]}\n" for row in sorted(counted, key=lambda r: r["number"] or 0) if row["failed"] == 1 and row["tests"]), encoding="utf-8")
sys.exit(1 if odd else 0)
