#!/usr/bin/env python3
"""Judge kept fuzz seeds again with the script's profile: tools/seed.py DIR [SEED ...] (every seed of DIR without SEEDs)."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import reader, diff
folder = R / sys.argv[1]
seeds = sys.argv[2:] or sorted(p.name for p in folder.glob("seed-*"))
for seed in seeds:
    name = seed if seed.startswith("seed-") else f"seed-{int(seed):05d}"
    case = json.loads((folder / name / "case.json").read_text())
    code, out, err = diff.run_script(Path(case["checkout"]), "592", case["records"])
    script = diff.read_script(code, out, err)
    mine, result = diff.read_reader(Path(case["checkout"]), 592, case["records"], dict(reader.SCRIPT_PROFILE))
    differences = [d for d in diff.compare(script, mine) if not d.startswith(("WITH A REPORT", "WITHOUT ONE"))]
    print(f"{'DIFF' if differences else 'SAME'}  {name}: script {script['exit']}, reader {mine['exit']}")
    for d in differences:
        print("   ", d[:400])
