#!/bin/bash
# q4.sh LABEL FILE [PREFIX...]: run one test file of my copy with the options of the check, as given or under PREFIX
SP=$SP
P=$SP/r696/P
label=$1; file=$2; shift 2
cd $P/repo || exit 9
mkdir -p $P/tmp $P/out
start=$(date +%s.%N)
env -u CI TMPDIR=$P/tmp PYTHONPATH=$P/repo/src PYTHONDONTWRITEBYTECODE=1 "$@" $SP/x39/venv/bin/python -m pytest --no-waves -q -p no:cacheprovider --tb=no -rA --junitxml=$P/out/q4-$label.xml tests/$file > $P/out/q4-$label.txt 2>&1
code=$?
end=$(date +%s.%N)
echo "$label $file exit=$code wall=$(echo "$end - $start" | bc) load=$(cat /proc/loadavg)" | tee -a $P/out/q4-summary.txt
tail -1 $P/out/q4-$label.txt
