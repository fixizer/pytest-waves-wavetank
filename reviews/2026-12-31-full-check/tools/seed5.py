"""Does raw5.py tell each of these changes of a clean record?  Each has to add a deviation of its own (run by hand, takes seconds)."""
import re, shutil, subprocess, sys
from pathlib import Path
CLONE, COMMIT, TESTS, SOURCE, TMP = sys.argv[1:6]
source = Path(SOURCE).read_text(encoding="utf-8")
name = Path(SOURCE).name
def run(text, label, file=name):
    place = Path(TMP) / "pc"
    shutil.rmtree(TMP, ignore_errors=True)
    place.mkdir(parents=True)
    (place / file).write_text(text, encoding="utf-8")
    done = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("raw5.py")), CLONE, COMMIT, TESTS, TMP + "/out", str(place)], capture_output=True, text=True)
    if done.returncode not in (0, 1) or "deviations:" not in done.stdout:
        return {f"FAILED {done.stderr[-300:]}"}
    return set(re.findall(r"^  \d+ x (.*)$", done.stdout, re.M)), done.stdout
base, output = run(source, "base")
print("the clean record alone:", sorted(base))
lines = source.split("\n")
def at(pattern, n=0):
    return [i for i, l in enumerate(lines) if re.search(pattern, l)][n]
def replaced(i, new):
    return "\n".join([*lines[:i], *([new] if isinstance(new, str) else new), *lines[i + 1:]])
def sub(i, old, new):
    assert old in lines[i], (old, lines[i])
    return replaced(i, lines[i].replace(old, new))
def stretched(i, more=165):
    """The run of the entry in line i takes ``more`` seconds longer: samples between, and every later time moved."""
    import datetime
    form = "%Y-%m-%dT%H:%M:%SZ"
    def moved(line, by):
        found = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)", line)
        if not found:
            return line
        return (datetime.datetime.strptime(found[1], form) + datetime.timedelta(seconds=by)).strftime(form) + line[20:]
    last = max(j for j in range(i) if "Z sample: " in lines[j])
    between = [moved(lines[last], 15 * (k + 1)) for k in range(more // 15)]
    after = [moved(l, more) for l in lines[last + 1:]]
    j = next(j for j, l in enumerate(after) if "this run: " in l)
    took = int(re.search(r"this run: (\d+) s, (\d+) samples", after[j])[1]); n = int(re.search(r"this run: (\d+) s, (\d+) samples", after[j])[2])
    after[j] = after[j].replace(f"this run: {took} s, {n} samples", f"this run: {took + more} s, {n + len(between)} samples")
    return "\n".join([*lines[:last + 1], *between, *after])
entry, this, sample = at(r"\| killed", 2), at("this run", 3), at("Z sample: ", 30)
state2 = at("Z state after")
cases = {
    "another commit before": sub(at("    commit: "), COMMIT, "0" * 64),
    "another commit after": sub(at("    commit: ", 1), COMMIT, "0" * 64),
    "a tree that is not clean": replaced(at("git status --porc", 1), ["    git status --porcelain --untracked-files=all: NOT EMPTY", "     M src/pytest_waves/run.py"]),
    "a hidden file": sub(at("hidden from git", 1), ": none", ":\n    ! tests/x.py"),
    "another version of pluggy after": sub(at("    pluggy ", 1), "1.7.0", "1.7.1"),
    "another package": replaced(at("    pluggy ", 1), [lines[at("    pluggy ", 1)], "    pytest-timeout 2.4.0"]),
    "another Python": sub(at("    python: ", 1), "3.15.3", "3.15.2"),
    "start anyway": sub(at("started with"), "no", "yes: the lines of this part do not count for a full check"),
    "another niceness": sub(at("    niceness"), "-10", "0"),
    "other cores": sub(at("    niceness"), "16,17", "0,17"),
    "a file above": sub(at("files that pytest"), "none", "/tmp/pytest.ini"),
    "a directory of a check": sub(at("directories of a check", 1), "none", "/tmp/x"),
    "a process of a check": sub(at("processes of a check", 1), " none", "\n    1 python tests/mutation_check.py"),
    "an out-of-memory kill in the state": sub(at("out-of-memory kills \\(oom", 1), ": 0", ": 1"),
    "the control reports fewer": sub(at("control \\(no"), TESTS, str(int(TESTS) - 4)),
    "a survivor": sub(entry, "killed   ", "SURVIVED "),
    "a survivor with its words": replaced(entry, re.sub(r"killed    (.*): tests failed: \d+", r"SURVIVED  \1: all tests passed", lines[entry])),
    "another name": sub(entry, "collection", "Collection"),
    "an entry left out": "\n".join(l for i, l in enumerate(lines) if i != entry),
    "a failing test left out": "\n".join(l for i, l in enumerate(lines) if i != at(r"\|  +tests/", 6)),
    "another count of failing tests": sub(entry, "tests failed: ", "tests failed: 1"),
    "no failing test": replaced(entry, re.sub(r"\d+$", "0", lines[entry])),
    "the line this run left out": "\n".join(l for i, l in enumerate(lines) if i != this),
    "a sample left out": "\n".join(l for i, l in enumerate(lines) if i != sample),
    "a load of 16 in a sample": replaced(sample, re.sub(r"load [\d.]+", "load 16.40", lines[sample])),
    "a mark": replaced(this, lines[this] + "; DOES NOT COUNT: a load of 16 or more"),
    "a file in a sample": sub(sample, "configuration files: none", "configuration files: /tmp/pytest.ini"),
    "a kill in a sample": sub(sample, "out-of-memory kills 0", "out-of-memory kills 1"),
    "other seconds": replaced(this, re.sub(r"this run: \d+ s", "this run: 90 s", lines[this])),
    "the exit code 1": sub(at("exit code: "), "0", "1"),
    "no exit code": "\n".join(l for i, l in enumerate(lines) if i != at("exit code: ")),
    "no state after": "\n".join(lines[:state2] + [""]),
    "cut off by a signal": "\n".join([*lines[:state2 - 1], lines[state2 - 1][:21] + "cut off by signal 15", *lines[state2:]]),
    "a failure of the script": "\n".join([*lines[:state2 - 1], lines[state2 - 1][:21] + "tests/mutation_part.py failed: x", *lines[state2:]]),
    "the tally": sub(at(" killed, "), "7 killed", "6 killed"),
    "a line not again": replaced(entry, [lines[entry][:21] + "| not again: " + re.sub(r": tests failed.*", "", lines[entry].split("killed    ")[1]) + ": failed with -n 8 and in no second look: tests/test_x.py::test_y", lines[entry]]),
    "output of the check": replaced(entry, [lines[entry][:21] + "| something else", lines[entry]]),
    "cut at the end": source[:-40],
    "a cut line": replaced(sample, lines[sample][:40] + " <<the line was cut here>>"),
    "a zero byte": replaced(sample, lines[sample] + "\0"),
    "the first line of the check": sub(at("entries \\d+ to"), "of the 1280", "of the 1281"),
    "another part in the command line": sub(0, "--part 98/183", "--part 99/183"),
    "four workers on the PC": source.replace("--workers 8", "--workers 4"),
    "a second run": source + source,
    "a gap of two minutes": source.replace(lines[sample] + "\n", "").replace("\n".join(lines[sample + 1:sample + 8]) + "\n", ""),
    "times that go back": sub(sample, lines[sample][:20], "2026-12-29T01:00:00Z"),
    "a long run": stretched(entry),
    "the five tests": replaced(at(r"\|  +tests/", 6), lines[at(r"\|  +tests/", 6)][:21] + "|             tests/test_registration.py::test_plugin_can_be_blocked_by_its_name"),
}
silent = 0
for label, text in cases.items():
    if text is None:
        continue
    assert text != source, label
    got = run(text, label)
    new = got if not isinstance(got, tuple) else {re.sub(r"\d+", "N", d) for d in got[0]} - {re.sub(r"\d+", "N", d) for d in base}
    silent += not new
    print(f"{'told  ' if new else 'SILENT'}  {label}: {sorted(new)[:4]}")
print("silent:", silent)
got = run(source, "x", "part-099-of-183.txt"); print("another file name:", sorted(got[0] - base))
