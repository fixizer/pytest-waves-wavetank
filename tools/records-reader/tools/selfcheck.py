#!/usr/bin/env python3
"""The reader against the expectations of the cases: tools/selfcheck.py [WORD ...]"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
import reader
bad = 0
for manifest in sorted((R / "cases").glob("*/case.json")):
    case = json.loads(manifest.read_text())
    if sys.argv[1:] and not any(w in case["name"] for w in sys.argv[1:]):
        continue
    if case.get("extra") is not None or case.get("env"):
        continue
    result = reader.judge(case["records"], Path(case["checkout"]), case["tests"], case.get("choices") or {})
    mark = "ok " if case["expect"] is None or case["expect"] == result.exit_code else "BAD"
    if mark == "BAD" or case["expect"] is None:
        print(f"{mark} {case['name']}: reader {result.exit_code}, expect {case['expect']} {result.error[:150]}")
    bad += mark == "BAD"
print("bad:", bad)
