#!/usr/bin/env python3
"""The implementer's real records of the trials of 322bc21, singly and in groups, through diff.one.

    tools/real.py [--show] [--lists] [--profile] [WORD ...]

records/ (and its base/, byhand/) were written by the part script of 322bc21 in clones of its narrowed commits (n1 ...
full); old-records/ by the part script of e8d91e0 in clones of e8d91e0's narrowed commits (o1 ... ofull).  Each record
is read in a clone of the commit that its first state names, with the records script of 322bc21: for old-records the
clones o1 ... hold that commit by name through `git replace` (its tree with the scripts of 322bc21), so that the
commit of the check is the commit of the record and the tree is clean.
"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import diff  # noqa: E402
import reader  # noqa: E402
T = Path("/root/pytest-waves-check/trials/r5/322bc21/records")
O = Path("/root/pytest-waves-check/trials/r5/322bc21/old-records")
CLONES = {"2c453f9": "n1", "01b8df6": "n2", "92f1779": "n3", "2766601": "nc", "ede4270": "nr", "608fc22": "nx",
          "322bc21": "full",
          "7cc90af": "o1", "53c5619": "o2", "733f279": "o3", "fccf36e": "oc", "c2be38d": "or", "a0a7b31": "ox",
          "e8d91e0": "ofull"}
SKIP = {"p-out.txt", "q-limits.txt"}


def commit_of(path: Path) -> str:
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("    commit: ") and not line.startswith("    commit: not read"):
            return line.split()[1][:7]
    return "2c453f9" if path.parent.name != "old-records" else "7cc90af"


def clone(commit: str, old: bool) -> tuple[Path, str]:
    name = CLONES.get(commit, "o1" if old else "n1")
    return R / "clones" / name, ("592" if name in ("full", "ofull") else "28")


show = "--show" in sys.argv
lists = "--lists" in sys.argv
profile = dict(reader.SCRIPT_PROFILE) if "--profile" in sys.argv else {}
words = [a for a in sys.argv[1:] if not a.startswith("--")]
groups = []
singles = [p for p in sorted(T.glob("*.txt")) if p.name not in SKIP and not p.name.endswith(".records.txt")]
singles += sorted((T / "base").glob("*.txt")) + sorted((T / "byhand").glob("*.txt"))
olds = [p for p in sorted(O.glob("*.txt"))]
for path in singles:
    label = str(path.relative_to(path.parents[1] if path.parent.name in ("base", "byhand") else path.parent))
    groups.append((label, commit_of(path), False, [str(path)]))
for path in olds:
    groups.append(("old/" + path.name, commit_of(path), True, [str(path)]))
base = sorted((T / "base").glob("*.txt"))
whole = [str(T / "base" / f"part-{k}-of-3.txt") for k in (1, 2, 3)]
groups.append(("base-whole-check", "92f1779", False, whole))
groups.append(("base-all", "92f1779", False, [str(p) for p in base]))
groups.append(("base-all-reversed", "92f1779", False, [str(p) for p in reversed(base)]))
n1 = [p for p in singles if commit_of(p) == "2c453f9" and p.parent == T]
groups.append(("n1-all", "2c453f9", False, [str(p) for p in n1]))
groups.append(("n1-all-reversed", "2c453f9", False, [str(p) for p in reversed(n1)]))
groups.append(("byhand-all", "2c453f9", False, [str(p) for p in sorted((T / "byhand").glob("*.txt"))]))
for stem in ("r1-broken", "r2-control", "s1-blockmark"):
    if (T / f"{stem}.records.txt").exists():
        groups.append((f"with-outputs-{stem}", commit_of(T / f"{stem}.txt"), False, [str(T / f"{stem}.txt"), str(T / f"{stem}.records.txt")]))
o1 = [p for p in olds if commit_of(p) == "7cc90af"]
groups.append(("old-o1-all", "7cc90af", True, [str(p) for p in o1]))
same = diffs = 0
for label, commit, old, records in groups:
    if words and not any(w in label for w in words):
        continue
    checkout, tests = clone(commit, old)
    differences, _s, _m = diff.one(checkout, tests, records, profile, show, label=f"{label} [{checkout.name}]", lists=lists)
    diffs += bool(differences)
    same += not differences
print(f"{same} same, {diffs} differ")
