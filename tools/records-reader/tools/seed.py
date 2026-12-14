#!/usr/bin/env python3
"""Show where the script and the reader (script profile) differ for seeds of fuzz/: tools/seed.py SEED ..."""
import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import reader, diff
for seed in sys.argv[1:]:
    case = json.loads((R / "fuzz" / f"seed-{int(seed):05d}" / "case.json").read_text())
    code, out, err = diff.run_script(Path(case["checkout"]), "592", case["records"])
    script = diff.read_script(code, out, err)
    mine, result = diff.read_reader(Path(case["checkout"]), 592, case["records"], dict(reader.SCRIPT_PROFILE))
    print(f"######## seed {seed}: script {script['exit']}, reader {mine['exit']}")
    for d in diff.compare(script, mine):
        if not d.startswith(("WITH A REPORT", "WITHOUT ONE")):
            print("   ", d[:300])
    names = (set(mine["again"]) ^ set(script["again"])) | {k[2] for k in {(a, b, c2) for a, b, c2, d2, e in script["lines"]} if False}
    for name in sorted(names):
        for line in out.splitlines():
            if repr(name) in line and (": counts" in line or "does not count" in line or "REPORTED" in line):
                print("   S:", line.strip().replace(str(R) + "/fuzz/", "")[:420])
        for l in result.lines.get(name, []):
            print("   R:", l.stamp, l.verdict, l.run.where(), "counts" if not l.reasons else l.reasons)
    print("   ", [l for l in out.splitlines() if l.startswith("exit code")])
