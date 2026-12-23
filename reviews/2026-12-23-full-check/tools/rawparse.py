"""A parse of the check's records of its own (neither tests/mutation_records.py nor the reviewer's reader): plain
line patterns, one table, every deviation from what a clean full check looks like."""
import ast, json, re, sys
from pathlib import Path
records, check = Path(sys.argv[1]), Path(sys.argv[2])
names = []
for node in ast.parse(check.read_text(encoding="utf-8")).body:
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        t = node.targets[0] if isinstance(node, ast.Assign) else node.target
        if getattr(t, "id", None) == "MUTATIONS":
            for e in node.value.elts:
                names.append(ast.literal_eval(e.elts[0] if isinstance(e, ast.Tuple) else e.args[0]))
number = {n: i for i, n in enumerate(names, 1)}
assert len(number) == len(names) == 326
rows, odd, stats = [], [], []
for path in sorted(records.glob("*.txt")):
    lines = path.read_text(encoding="utf-8").split("\n")
    head = lines[0]
    k = re.search(r"-- --part (\d+)/(\d+)$", head)
    if "form 4, a part:" not in head: odd.append((path.name, "head", head[:120]))
    if any("DOES NOT COUNT" in l for l in lines): odd.append((path.name, "mark"))
    if any("cut here" in l or "failed:" in l and "tests/mutation_part.py failed" in l or "cut off" in l for l in lines): odd.append((path.name, "cut/failed"))
    ctl = [l for l in lines if re.search(r"\| \S+ +control \(no change\)", l)]
    if len(ctl) != 1 or not ctl[0].endswith("| ok        control (no change): 592 tests passed"): odd.append((path.name, "control", ctl))
    codes = [l[21:] for l in lines if re.match(r"\S+ exit code: ", l)]
    if codes != ["exit code: 0"]: odd.append((path.name, "code", codes))
    states = [i for i, l in enumerate(lines) if re.match(r"\S+Z state (before|after)$", l)]
    if len(states) != 2: odd.append((path.name, "states", len(states)))
    def block(i):
        out = []
        for l in lines[i + 1:]:
            if not l.startswith("    "): break
            out.append(l)
        return out
    a, b = block(states[0]), block(states[1])
    skip = ("niceness", "started with", "df -h", "tmpfs", "Filesystem", "variables", "out-of-memory", "load", "free", "Mem", "Swap")
    da = [l for l in a if l not in b]; db = [l for l in b if l not in a]
    stats.append((path.name, da, db))
    this = 0; cur = None
    for l in lines:
        m = re.match(r"(\S+Z) \| (killed|SURVIVED|STALE|BROKEN)\s+(.*)$", l)
        if m:
            body = m[3]; f = re.match(r"(.*): tests failed: (\d+)$", body)
            name = f[1] if f else body
            cur = dict(rec=path.name, time=m[1], verdict=m[2], name=name, n=int(f[2]) if f else None, no=number.get(name), tests=[], run=None)
            rows.append(cur)
            continue
        m = re.match(r"\S+Z \|             (\S.*)$", l)
        if m and cur is not None: cur["tests"].append(m[1]); continue
        m = re.match(r"\S+Z this run: (.*)$", l)
        if m:
            this += 1
            if cur is not None: cur["run"] = m[1]
    want = 1 + sum(r["rec"] == path.name for r in rows)
    if this != want: odd.append((path.name, "this-run lines", this, want))
parts = [r for r in rows if r["rec"].startswith("part-")]
print("records", len(list(records.glob("*.txt"))), "entry lines", len(rows), "in parts", len(parts))
print("verdicts", {v: sum(r["verdict"] == v for r in rows) for v in ("killed", "SURVIVED", "STALE", "BROKEN")})
print("every entry once in the parts:", sorted(r["no"] for r in parts) == list(range(1, 327)), "unknown names", [r["name"] for r in rows if r["no"] is None])
print("deviations", odd)
secs = [int(re.match(r"(\d+) s", r["run"])[1]) for r in rows]
gaps = [float(re.search(r"at most ([\d.]+) s apart", r["run"])[1]) for r in rows]
load = [float(re.search(r"load at most ([\d.]+)", r["run"])[1]) for r in rows]
tmp = [int(re.search(r"temporary directory at least (\d+) MB", r["run"])[1]) for r in rows]
mem = [int(re.search(r"memory available at least (\d+) MB", r["run"])[1]) for r in rows]
oom = {re.search(r"out-of-memory kills (\d+)", r["run"])[1] for r in rows}
conf = {re.search(r"configuration files: (.*)$", r["run"])[1] for r in rows}
print(f"seconds {min(secs)}..{max(secs)} mean {sum(secs)/len(secs):.1f}; gap max {max(gaps)}; load max {max(load)}; tmp min {min(tmp)}; mem min {min(mem)}; oom {oom}; conf {conf}")
from collections import Counter
c = Counter(r["n"] for r in parts); print("failing tests per entry 1..6:", [(k, c[k]) for k in range(1, 7)])
diff = Counter()
for n, da, db in stats:
    for l in da: diff["- " + re.sub(r"\d+", "N", l.strip())[:90]] += 1
    for l in db: diff["+ " + re.sub(r"\d+", "N", l.strip())[:90]] += 1
print("state before/after differences:"); [print("  ", v, k) for k, v in diff.most_common(20)]
json.dump(rows, open(sys.argv[3], "w"), indent=1)
