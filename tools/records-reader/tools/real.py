#!/usr/bin/env python3
"""The implementer's real records of ea6c291, singly and in groups, through diff.one: tools/real.py [--show] [WORD ...]"""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import diff
T = Path("/root/pytest-waves-check/trials/r3/ea6c291/records")
CLONES = {"ea6c291": R / "repo", "5c0f704": R / "clones/n1", "46a7ccf": R / "clones/n2", "be09dd3": R / "clones/n3",
          "c41836f": R / "clones/nc", "fd8f307": R / "clones/nr"}
TESTS = {"ea6c291": "592", "5c0f704": "28", "46a7ccf": "28", "be09dd3": "28", "c41836f": "28", "fd8f307": "28"}
SKIP = {"p-out.txt", "q-limits.txt", "r1-broken.records.txt", "r2-control.records.txt"}

def commit_of(path: Path) -> str:
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("    commit: ") and not line.startswith("    commit: not read"):
            return line.split()[1][:7]
    return "5c0f704"

show = "--show" in sys.argv
words = [a for a in sys.argv[1:] if not a.startswith("--")]
groups = []
for path in sorted(T.glob("*.txt")):
    if path.name not in SKIP:
        groups.append((path.stem, commit_of(path), [str(path)]))
base = sorted((T / "base").glob("*.txt"))
for path in base:
    groups.append(("base/" + path.stem, "be09dd3", [str(path)]))
groups.append(("base-whole-check", "be09dd3", [str(T / "base" / f"part-{k}-of-3.txt") for k in (1, 2, 3)]))
groups.append(("base-all", "be09dd3", [str(p) for p in base]))
groups.append(("base-all-reversed", "be09dd3", [str(p) for p in reversed(base)]))
n1 = [p for p in sorted(T.glob("*.txt")) if p.name not in SKIP and commit_of(p) == "5c0f704"]
groups.append(("n1-all", "5c0f704", [str(p) for p in n1]))
same = diffs = 0
for label, commit, records in groups:
    if words and not any(w in label for w in words):
        continue
    differences, _s, _m = diff.one(CLONES[commit], TESTS[commit], records, {}, show, label=label)
    diffs += bool(differences)
    same += not differences
print(f"{same} same, {diffs} differ")
