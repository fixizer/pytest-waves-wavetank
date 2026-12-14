"""check_records.py --repo CLONE --tests T --parts N RECORD ...

What plan section 6 asks for at the end of a full check, from the records of tests/mutation_part.py alone:
  * the first lines of the parts name parts that together hold entries 1 to n, each once
  * every control line gives the number of tests of the suite
  * the names of the lines that count are the names of the list, each once
and, on the way, what the states say.  A record is split into the runs of the script that it holds (the script appends).
"""
import importlib.util, os, re, sys
from pathlib import Path

args = sys.argv[1:]
def option(name):
    value = args[args.index(name) + 1]; del args[args.index(name):args.index(name) + 2]; return value
repo, tests, parts = Path(option("--repo")), int(option("--tests")), int(option("--parts"))
spec = importlib.util.spec_from_file_location("mutation_check", repo / "tests/mutation_check.py")
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
NAMES = [m.name for m in module.MUTATIONS]
FIVE = ("test_two_services_whose_only_configuration_file_is_in_the_first_are_a_configuration_error", "test_file_that_lf_skips_counts",
        "tests/test_registration.py::test_plugin_can_be_blocked_by_its_name")
VERDICT = re.compile(r"(killed|SURVIVED|STALE|BROKEN) +(.*): (tests failed: (\d+)|all tests passed|the text stands \d+ times in \S+|pytest ended with exit code -?\d+ and no test result)$")
problems, notes = [], []

def runs_of(path):
    """Split a record into the runs of the script: each begins with a line 'state before' or a state alone."""
    runs, run = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ state before$", raw):
            run = {"file": path.name, "lines": [], "states": []}; runs.append(run)
        if run is None:
            run = {"file": path.name, "lines": [], "states": []}; runs.append(run)
        run["lines"].append(raw)
    return runs

def parse(run):
    run.update(part=None, control=None, verdicts=[], exit=None, cut=False, command=None, state_labels=[])
    current = None
    state = None
    for raw in run["lines"]:
        if raw.startswith("    ") and state is not None:
            state.append(raw.strip()); continue
        stamp, text = raw[:20], raw[21:]
        state = None
        if text.startswith("state "):
            state = [text]; run["states"].append(state); run["state_labels"].append(text[6:]); continue
        if text.startswith("command: "): run["command"] = text[9:]; continue
        if text.startswith("sample: "): continue
        if text.startswith("cut off by signal"): run["cut"] = True; continue
        if text.startswith("exit code: "): run["exit"] = int(text[11:]); continue
        found = re.match(r"part (\d+)/(\d+): entries (\d+) to (\d+) of the (\d+) selected$", text)
        if found and run["part"] is None and run["control"] is None:
            run["part"] = tuple(map(int, found.groups())); continue
        if re.match(r"(ok|FAILED) +control \(no change\)", text):
            passed = re.search(r"(\d+|\?) tests passed", text)
            current = {"stamp": stamp, "verdict": text.split()[0], "name": None, "failed": [], "shown": [], "run": None}
            run["control"] = current; current["passed"] = passed.group(1) if passed else None; continue
        found = VERDICT.match(text)
        if found and text[9:10] == " ":
            current = {"stamp": stamp, "verdict": found[1], "name": found[2], "count": int(found[4]) if found[4] else None, "shown": [], "run": None}
            run["verdicts"].append(current); continue
        if text.startswith(" " * 12) and current is not None and current["run"] is None:
            current["shown"].append(text.strip()); continue
        if text.startswith("this run: ") and current is not None and current["run"] is None:
            current["run"] = text; continue
    return run

runs = [parse(run) for path in map(Path, args) for run in runs_of(path)]
print(f"{len(args)} records, {len(runs)} runs of the script")
reference = None
for run in runs:
    where = f"{run['file']} ({run['lines'][0][:20]})"
    labels = run["state_labels"]
    kind = "state alone" if run["command"] is None else ("part %d/%d" % run["part"][:2] if run["part"] else "by name")
    ended = "cut off (signal caught)" if run["cut"] else ("exit code %s" % run["exit"] if run["exit"] is not None else "NO END (killed, or still running)")
    if run["command"] is None:
        print(f"  {where}: {kind}: {labels}"); continue
    control = run["control"]
    print(f"  {where}: {kind}; control {control['verdict'] + ' ' + str(control['passed']) if control else 'NO LINE'}; "
          f"{len(run['verdicts'])} lines; {ended}; states {labels}")
    # the states
    for state in run["states"]:
        facts = {line.split(":", 1)[0]: line.split(":", 1)[1].strip() for line in state if ":" in line}
        python = facts.get("python"); commit = facts.get("commit")
        first = next((i for i, l in enumerate(state) if l.startswith("python -m pip list")), len(state))
        last = next((i for i, l in enumerate(state) if l.startswith("variables taken out")), len(state))
        packages = tuple(state[first + 1:last])
        identity = (commit, python, packages)
        if reference is None: reference = identity
        elif identity != reference: problems.append(f"{where}: commit, Python or packages differ from the first record's ({state[0]})")
        if facts.get("git status --porcelain --untracked-files=all") != "empty": problems.append(f"{where}: {state[0]}: git status not empty")
        if facts.get("files that pytest would read as its configuration, there and above") != "none": problems.append(f"{where}: {state[0]}: a configuration file")
        if state[0] == "state before" and facts.get("directories of a check in the temporary directory") != "none": problems.append(f"{where}: a directory of a check was there before the part")
        if facts.get("processes of a check or of its runs") != "none": problems.append(f"{where}: {state[0]}: processes of a check were running")
    if "before" not in labels: problems.append(f"{where}: no state before")
    if not any(label.startswith("after") for label in labels): problems.append(f"{where}: no state after: run the --state form")
    if control is None or control["verdict"] != "ok": problems.append(f"{where}: no passing control: its lines do not count")
    elif control["passed"] != str(tests): problems.append(f"{where}: the control line gives {control['passed']} tests, not {tests}")
    for line in run["verdicts"]:
        line["where"] = where; line["counts"] = True; line["why"] = ""
        if control is None or control["verdict"] != "ok": line["counts"], line["why"] = False, "no passing control"
        elif line["run"] is None: line["counts"], line["why"] = False, "no 'this run' line follows it (the script was stopped within the second)"
        elif "DOES NOT COUNT" in line["run"]: line["counts"], line["why"] = False, line["run"].split("DOES NOT COUNT: ")[1]
        if line["name"] not in NAMES: problems.append(f"{where}: a line with a name that is not in the list: {line['name']!r}")
        if line["verdict"] == "killed" and line["count"] <= 5 and line["shown"] and all(any(f in s for f in FIVE) for s in line["shown"] if s != "..."):
            notes.append(f"{where}: {line['name']!r} is killed only by the cases that depend on the environment: it runs again by name")
    if run["part"]:
        k, n, first, last, selected = run["part"]
        if (n, selected) == (parts, len(NAMES)):
            expected = NAMES[first - 1:last]
            got = [line["name"] for line in run["verdicts"]]
            if got != expected[:len(got)]: problems.append(f"{where}: the names of the lines are not those of entries {first} to {last}")
            if len(got) < len(expected): notes.append(f"{where}: part {k}/{n} has lines for {len(got)} of its {len(expected)} entries: {len(expected) - len(got)} run by name")

# the parts
whole = [run for run in runs if run["part"] and run["part"][1] == parts and run["part"][4] == len(NAMES)]
held = {}
for run in whole:
    k, n, first, last, selected = run["part"]
    for number in range(first, last + 1): held.setdefault(number, []).append(f"{run['file']} ({run['lines'][0][:20]})")
missing = [n for n in range(1, len(NAMES) + 1) if n not in held]
twice = {n: w for n, w in held.items() if len(w) > 1}
print(f"parts {parts}: {len(whole)} runs with a first line 'part K/{parts} ... of the {len(NAMES)} selected'; entries held: {len(held)} of {len(NAMES)}")
if missing: problems.append(f"no part holds entries {missing}")
if twice: problems.append(f"entries held by more than one run of a part (which one counts is not said): { {n: w for n, w in list(twice.items())[:3]} }{' ...' if len(twice) > 3 else ''}")
# the names of the lines that count
counting = {}
for run in runs:
    for line in run["verdicts"]:
        if line["counts"]: counting.setdefault(line["name"], []).append(line)
        else: notes.append(f"{line['where']}: the line of {line['name']!r} ({line['verdict']}) does not count: {line['why']}")
for name in NAMES:
    lines = counting.get(name, [])
    if not lines: problems.append(f"no line that counts for {name!r}")
    elif len(lines) > 1: problems.append(f"{len(lines)} lines that count for {name!r}: {[(l['where'], l['verdict']) for l in lines]}")
    elif lines[0]["verdict"] != "killed": problems.append(f"{name!r}: {lines[0]['verdict']} ({lines[0]['where']})")
print("notes:"); [print("  " + n) for n in notes] or print("  none")
print("problems:"); [print("  " + p) for p in problems] or print("  none")
sys.exit(1 if problems else 0)
