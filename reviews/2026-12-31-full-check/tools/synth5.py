"""A whole check made up from one clean record, to see that raw5.py is silent for it and tells what is wrong over all machines."""
import datetime, re, shutil, subprocess, sys
from pathlib import Path
CLONE, COMMIT, TESTS, SOURCE, TMP = sys.argv[1:6]
sys.argv = ["raw5.py", CLONE, COMMIT, TESTS, TMP + "/none"]
text = Path(SOURCE).read_text(encoding="utf-8")
import ast
tree = ast.parse((Path(CLONE) / "tests/mutation_check.py").read_text(encoding="utf-8"))
entries = next([ast.literal_eval(e.elts[0] if isinstance(e, ast.Tuple) else e.args[0]) for e in n.value.elts] for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign)) and getattr(n.targets[0] if isinstance(n, ast.Assign) else n.target, "id", None) == "MUTATIONS")
PARTS = 184
SHARES = {"pc": 118, "board-1": 22, "board-2": 22, "board-3": 22}
lines = text.split("\n")[:-1]
state = [i for i, l in enumerate(lines) if "Z state before" in l][0], [i for i, l in enumerate(lines) if "Z state after" in l][0]
before = lines[state[0] + 1:next(i for i, l in enumerate(lines) if "Z command: " in l)]
after = lines[state[1] + 1:]
form = "%Y-%m-%dT%H:%M:%SZ"
def record(machine, part, clock):
    """One clean record: every run of the tests takes 60 s, with a sample every 15 s."""
    board = machine != "pc"
    first, last = (part - 1) * len(entries) // PARTS, part * len(entries) // PARTS
    top = "MACHINES/check"
    here = lambda ls: [l.replace("MACHINES/trials", top) for l in ls]
    cores, workers = ("0-7", 4) if board else ("16-31", 8)
    out = []
    stamp = lambda: (clock[0]).strftime(form)
    def say(t): out.append(f"{stamp()} {t}")
    say(f"tests/mutation_part.py, form 4, a part: {top}/env/bin/python tests/mutation_part.py {top}/records/part-{part:03}-of-{PARTS}.txt --nice -10 --cores {cores} -- --workers {workers} --part {part}/{PARTS}")
    say("state before")
    b = here(before)
    if board:
        b = [l.replace(",".join(map(str, range(16, 32))), ",".join(map(str, range(8)))) for l in b]
    out.extend(b)
    say(f"command: {top}/env/bin/python {top}/clone/tests/mutation_check.py --workers {workers} --part {part}/{PARTS}")
    sample = lambda: say("sample: load 5.00, waited for a processor 1.0 s, memory available 50000 MB, out-of-memory kills 0, temporary directory 30000 MB free, configuration files: none")
    sample()
    say(f"| part {part}/{PARTS}: entries {first + 1} to {last} of the {len(entries)} selected")
    def run(line, tests=()):
        for _ in range(3):
            clock[0] += datetime.timedelta(seconds=15); sample()
        clock[0] += datetime.timedelta(seconds=15)
        say("| " + line); sample()
        for t in tests: say("|             " + t)
        say("this run: 60 s, 5 samples at most 15.0 s apart, load at most 5.00, waited for a processor 0.0 s, memory available at least 50000 MB, out-of-memory kills 0, temporary directory at least 30000 MB free, configuration files: none")
    run(f"ok        control (no change): {TESTS} tests passed")
    for name in entries[first:last]:
        run(f"killed    {name}: tests failed: 1", ["tests/test_changes.py::test_x[sequential]"])
    say(f"| {last - first} killed, 0 SURVIVED, 0 STALE, 0 BROKEN"); say("exit code: 0"); say("state after")
    out.extend(here(after))
    return "\n".join(out) + "\n"
def build(root):
    shutil.rmtree(root, ignore_errors=True)
    part = 0
    for machine, share in SHARES.items():
        clock = [datetime.datetime(2026, 12, 29, 11, 0, 0)]
        (Path(root) / machine).mkdir(parents=True)
        for _ in range(share):
            part += 1
            (Path(root) / machine / f"part-{part:03}-of-{PARTS}.txt").write_text(record(machine, part, clock), encoding="utf-8")
            clock[0] += datetime.timedelta(seconds=2)
def read(root, *more):
    done = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("raw5.py")), CLONE, COMMIT, TESTS, root + "-out", *[f"{root}/{m}" for m in SHARES], *more], capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr
root = TMP
build(root)
code, out, err = read(root)
print("clean:", code, err[-300:]); print(out[:2600])
def broken(label, change):
    build(root); change(Path(root)); code, out, err = read(root)
    print(f"{'told  ' if code == 1 else 'SILENT'} {label}:", [l.strip() for l in out.split("deviations:")[1].split("\n")[1:] if re.match(r"  \d+ x", l)][:6], err[-200:])
broken("a part that no machine ran", lambda r: (r / "board-2" / "part-150-of-184.txt").unlink())
broken("a part on two machines", lambda r: shutil.copy(r / "board-2" / "part-150-of-184.txt", r / "board-3" / "part-150-of-184.txt"))
def other(r):
    p = r / "board-3" / "part-170-of-184.txt"; p.write_text(p.read_text().replace("pytest-xdist 3.9.0", "pytest-xdist 3.8.0"))
broken("another version on a board in one part", other)
def python(r):
    p = r / "board-1" / "part-120-of-184.txt"; p.write_text(p.read_text().replace(" 3.15.3", " 3.15.2"))
broken("another Python on a board in one part", python)
def survivor(r):
    p = r / "pc" / "part-007-of-184.txt"; t = p.read_text(); m = re.search(r"\| killed    (.*): tests failed: 1\n[^\n]*sample[^\n]*\n[^\n]*\|             [^\n]*\n", t)
    p.write_text(t.replace(m[0], m[0].split("\n")[0].replace("killed   ", "SURVIVED ").replace("tests failed: 1", "all tests passed") + "\n" + m[0].split("\n")[1] + "\n", 1).replace("7 killed, 0 SURVIVED", "6 killed, 1 SURVIVED").replace("exit code: 0", "exit code: 1"))
broken("a survivor on the PC", survivor)
shutil.rmtree(root); shutil.rmtree(root + "-out", ignore_errors=True)
