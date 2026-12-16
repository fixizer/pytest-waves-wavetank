#!/usr/bin/env python3
"""The implementer's 88 cases of the last round, in form 4 (r4/cases/mine/NAME/new), through diff.one.

Each is read as runcases4.py of the implementer reads it: in the clone n3 (28 tests) or full (592) of 3409401, the
records in the order of its case.json (r3/ea6c291/cases/NAME), with PATH=/nonexistent for "nogit", a dirty clone
for "dirty", and every .txt of the folder for "output".  tools/impl.py [--show] [--lists] [--profile] [WORD ...]"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import diff, reader
SPECS = Path("/root/pytest-waves-check/trials/r3/ea6c291/cases")
MINE = Path("/root/pytest-waves-check/trials/r4/cases/mine")
show = "--show" in sys.argv
lists = "--lists" in sys.argv
profile = dict(reader.SCRIPT_PROFILE) if "--profile" in sys.argv else {}
words = [a for a in sys.argv[1:] if not a.startswith("--")]
same = differ = 0
for directory in sorted(SPECS.iterdir()):
    if not (directory / "case.json").exists() or (words and not any(w in directory.name for w in words)):
        continue
    spec = json.loads((directory / "case.json").read_text())
    folder = MINE / directory.name / "new"
    if not folder.exists():
        print(f"MISSING {directory.name}")
        continue
    clone = "full" if spec.get("clone") == "full" else "n3"
    tests = "592" if clone == "full" else "28"
    names = spec.get("order") or spec["records"]
    paths = [str(folder / name) for name in names]
    if spec.get("output"):
        paths = sorted(str(p) for p in folder.glob("*.txt"))
    checkout = R / "clones" / ("n3-dirty" if spec.get("dirty") else clone)
    env = {"PATH": "/nonexistent"} if spec.get("env") == "nogit" else None
    differences, s, m = diff.one(checkout, tests, paths, profile, show, label=f"{directory.name} [{spec.get('rules', '')[:70]}]", lists=lists, env=env)
    same += not differences
    differ += bool(differences)
print(f"{same} same, {differ} differ")
