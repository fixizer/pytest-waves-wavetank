#!/bin/bash
# Run the script under review on a case of cases/: tools/script.sh CASE [filter]
SP=$SP
R=$SP/rea6/R
case_dir=$R/${CASES:-cases}/$1
$SP/x39/venv/bin/python -B - "$case_dir/case.json" <<'PY'
import json, subprocess, sys
case = json.load(open(sys.argv[1]))
import os
python = "$SP/x39/venv/bin/python"
done = subprocess.run([python, "-B", "tests/mutation_records.py", *(case.get("extra") if case.get("extra") is not None else ["--tests", str(case["tests"])]), *case["records"]], cwd=case["checkout"], capture_output=True, text=True, env={**os.environ, **(case.get("env") or {})})
print(done.stdout + done.stderr, end="")
print("rc=%d" % done.returncode)
PY
