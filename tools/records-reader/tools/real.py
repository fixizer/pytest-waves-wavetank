#!/usr/bin/env python3
"""The implementer's real records of e8d91e0 (3409401), singly and in groups, through diff.one: tools/real.py [--show] [--lists] [--profile] [WORD ...]"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import diff
import reader
T = Path("/root/pytest-waves-check/trials/r4/3409401/records")
E = Path("/root/pytest-waves-check/trials/r4/e8d91e0/records")
CLONES = {"6980144": "n1", "a8b115f": "n2", "ce48c48": "n3", "aad6026": "nc", "23bc875": "nr", "73b89a7": "nx",
          "3409401": "full", "1ad075a": "e8n1"}
SKIP = {"p-out.txt", "q-limits.txt"}

def commit_of(path: Path) -> str:
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("    commit: ") and not line.startswith("    commit: not read"):
            return line.split()[1][:7]
    return "6980144"

def clone(commit: str) -> tuple[Path, str]:
    name = CLONES.get(commit, "n1")
    return R / "clones" / name, ("592" if name == "full" else "28")

show = "--show" in sys.argv
lists = "--lists" in sys.argv
profile = dict(reader.SCRIPT_PROFILE) if "--profile" in sys.argv else {}
words = [a for a in sys.argv[1:] if not a.startswith("--")]
groups = []
singles = [p for p in sorted(T.glob("*.txt")) if p.name not in SKIP and not p.name.endswith(".records.txt")]
singles += sorted((T / "base").glob("*.txt")) + sorted((T / "byhand").glob("*.txt")) + sorted(E.glob("*.txt"))
for path in singles:
    groups.append((str(path.relative_to(path.parents[1] if path.parent.name in ("base", "byhand") else path.parent)), commit_of(path), [str(path)]))
base = sorted((T / "base").glob("*.txt"))
whole = [str(T / "base" / f"part-{k}-of-3.txt") for k in (1, 2, 3)]
groups.append(("base-whole-check", "ce48c48", whole))
groups.append(("base-all", "ce48c48", [str(p) for p in base]))
groups.append(("base-all-reversed", "ce48c48", [str(p) for p in reversed(base)]))
n1 = [p for p in singles if commit_of(p) == "6980144" and p.parent == T]
groups.append(("n1-all", "6980144", [str(p) for p in n1]))
groups.append(("n1-all-reversed", "6980144", [str(p) for p in reversed(n1)]))
groups.append(("byhand-all", "6980144", [str(p) for p in sorted((T / "byhand").glob("*.txt"))]))
groups.append(("with-outputs-r1", "23bc875", [str(T / "r1-broken.txt"), str(T / "r1-broken.records.txt")]))
groups.append(("with-outputs-r2", "aad6026", [str(T / "r2-control.txt"), str(T / "r2-control.records.txt")]))
groups.append(("with-outputs-s1", "6980144", [str(T / "s1-blockmark.txt"), str(T / "s1-blockmark.records.txt")]))
same = diffs = 0
for label, commit, records in groups:
    if words and not any(w in label for w in words):
        continue
    checkout, tests = clone(commit)
    differences, _s, _m = diff.one(checkout, tests, records, profile, show, label=label, lists=lists)
    diffs += bool(differences)
    same += not differences
print(f"{same} same, {diffs} differ")
