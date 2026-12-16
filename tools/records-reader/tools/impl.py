#!/usr/bin/env python3
"""The implementer's own cases, as it read them for 322bc21, through diff.one: its 88 cases of the round of 2884f2d
(rr/mine-new, form 4 with the commits of n3 and full of 322bc21) and its 40 cases of the round of ea6c291
(rr/rcases-new, with the commit of n3 of 322bc21), each in the order in which the implementer gave the records.

    tools/impl.py [--show] [--lists] [--profile] [mine|rcases] [WORD ...]
"""
import json
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import diff  # noqa: E402
import reader  # noqa: E402
SPECS = Path("/root/pytest-waves-check/trials/r3/ea6c291/cases")
MINE = Path("/root/pytest-waves-check/trials/r5/rr/mine-new")
R4 = Path("/root/pytest-waves-check/trials/r4/rcases")
RC = Path("/root/pytest-waves-check/trials/r5/rr/rcases-new")
show = "--show" in sys.argv
lists = "--lists" in sys.argv
profile = dict(reader.SCRIPT_PROFILE) if "--profile" in sys.argv else {}
words = [a for a in sys.argv[1:] if not a.startswith("--")]
which = {"mine", "rcases"} & set(words) or {"mine", "rcases"}
words = [w for w in words if w not in ("mine", "rcases")]
same = differ = 0
if "mine" in which:
    for directory in sorted(SPECS.iterdir()):
        if not (directory / "case.json").exists() or (words and not any(w in directory.name for w in words)):
            continue
        spec = json.loads((directory / "case.json").read_text())
        folder = MINE / directory.name
        if not folder.exists():
            print(f"MISSING {directory.name}")
            continue
        clone = "full" if spec.get("clone") == "full" else "n3"
        tests = "592" if clone == "full" else "28"
        names = spec.get("order") or spec["records"]
        paths = [str(folder / name) for name in names]
        if spec.get("output"):
            paths = sorted(str(p) for p in folder.glob("*.txt"))
        env = {"PATH": "/nonexistent"} if spec.get("env") == "nogit" else None
        checkout = R / "clones" / ("n3-dirty" if spec.get("dirty") else clone)
        differences, s, m = diff.one(checkout, tests, paths, profile, show,
                                     label=f"mine/{directory.name} [{spec.get('rules', '')[:60]}]", lists=lists, env=env)
        same += not differences
        differ += bool(differences)
if "rcases" in which:
    for directory in sorted(p for p in RC.iterdir() if p.is_dir()):
        if words and not any(w in directory.name for w in words):
            continue
        reading = R4 / f"{directory.name}.new.out"
        listed = next((line for line in reading.read_text().splitlines() if line.startswith("records: ")), None) if reading.exists() else None
        if listed is not None:
            names = [Path(path).name for path in listed[len("records: "):].split(", ")]
        else:
            names = sorted((p.name for p in directory.glob("*.txt")), key=lambda name: (not name.startswith("part-"), name))
        paths = [str(directory / name) for name in names]
        differences, s, m = diff.one(R / "clones" / "n3", "28", paths, profile, show, label=f"rcases/{directory.name}", lists=lists)
        same += not differences
        differ += bool(differences)
print(f"{same} same, {differ} differ")
