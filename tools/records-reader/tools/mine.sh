#!/bin/bash
# Run the reviewer's reader on a case of cases/: tools/mine.sh CASE [--choice K=V ...]
SP=$SP
R=$SP/re8/R
case_dir=$R/${CASES:-cases}/$1; shift
$SP/x39/venv/bin/python -B - "$case_dir/case.json" "$@" <<'PY'
import json, sys
sys.path.insert(0, "$SP/re8/R")
import reader
from pathlib import Path
case = json.load(open(sys.argv[1]))
choices = dict(case.get("choices") or {})
args = sys.argv[2:]
while args:
    if args.pop(0) == "--choice":
        k, _, v = args.pop(0).partition("="); choices[k] = v
result = reader.judge(case["records"], Path(case["checkout"]), case["tests"], choices)
out = reader.show(result, case["tests"]).split("\n")
# keep it short: drop the runs that are plain killed parts of the base
keep = []
skip = False
for line in out:
    if line.startswith("== ") and "_base/" not in line and "part-" in line and False:
        pass
    keep.append(line)
text = "\n".join(keep)
import re
text = re.sub(r"(== part-\d\d-of-29\.txt#1 \([^)]*\): a part \d+/29 of the whole list\n(   [^\n]*\n)*)", lambda m: "" if "NO LINE" not in m.group(0) and "does not count" not in m.group(0) else m.group(0), text + "\n")
print(text)
PY
