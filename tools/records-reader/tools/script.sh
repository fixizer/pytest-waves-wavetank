#!/bin/bash
# Run the script under review on a case of cases/: tools/script.sh CASE [filter]
SP=$SP
R=$SP/r288/R
case_dir=$R/cases/$1
$SP/x39/venv/bin/python -B - "$case_dir/case.json" <<'PY'
import json, subprocess, sys
case = json.load(open(sys.argv[1]))
python = "$SP/x39/venv/bin/python"
done = subprocess.run([python, "-B", "tests/mutation_records.py", "--tests", str(case["tests"]), *case["records"]], cwd=case["checkout"], capture_output=True, text=True)
print(done.stdout + done.stderr, end="")
print("rc=%d" % done.returncode)
PY
