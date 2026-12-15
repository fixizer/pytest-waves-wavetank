#!/usr/bin/env python3
"""The implementer's 88 cases of ea6c291 through diff.one, each on the records of its new/ as its new.out names them."""
import json, shlex, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import diff
T = Path("/root/pytest-waves-check/trials/r3/ea6c291/cases")
show = "--show" in sys.argv
words = [a for a in sys.argv[1:] if not a.startswith("--")]
same = differ = 0
for directory in sorted(T.iterdir()):
    if not (directory / "case.json").exists() or (words and not any(w in directory.name for w in words)):
        continue
    case = json.loads((directory / "case.json").read_text())
    first = (directory / "new.out").read_text().splitlines()[0]
    argv = shlex.split(first[2:])
    assert argv[0] == "tests/mutation_records.py", first
    tests, records = argv[2], [str(directory / "new" / name) for name in argv[3:]]
    commit = case.get("clone") == "full"
    checkout = R / ("repo" if commit else ("clones/n3-dirty" if case.get("dirty") else "clones/n3"))
    env = {"PATH": "/nonexistent"} if case.get("env") == "nogit" else None
    profile = dict(diff.reader.SCRIPT_PROFILE) if "--profile" in sys.argv else {}
    differences, s, m = diff.one(checkout, tests, records, profile, show, label=f"{directory.name} [{case.get('rules', '')[:70]}]", env=env)
    expected = (directory / "new.out").read_text().splitlines()[1]
    if not expected.startswith(f"exit {s}"):
        print(f"      the script gives {s} here, its new.out says {expected!r}")
    same += not differences
    differ += bool(differences)
print(f"{same} same, {differ} differ")
