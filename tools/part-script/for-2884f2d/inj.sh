#!/bin/bash
# inj.sh NAME POINT [SIGNAL] [-- ARGUMENT ...]: inject.py in a session of its own; then the exit code, the end of the
# record, what is left, and the removal of the directory that the record's last state names.
SP=$SP
P=$SP/r288/P; R=/root/pytest-waves-review-records/r288; name=$1
setsid -w $SP/x39/venv/bin/python -B $P/tools/inject.py "$@" > $P/out/$name-stdout.txt 2>&1
code=$?
echo "exit code $code"
grep -a "INJECT\|WATCHDOG\|Traceback\|Error\|main() returned" $P/out/$name-stdout.txt | cut -c1-250
echo "-- the record from its last command line on (samples and state details cut):"
start=$(grep -an "Z command: " $R/$name.txt | tail -1 | cut -d: -f1)
tail -n +$start $R/$name.txt | grep -av " sample: " | grep -a "^2026\|    commit\|    git status\|    python -m pip\|    directories\|    processes\|^    [0-9]" | cut -c1-260
sleep 0.3
$P/tools/left.sh $R/$name.txt remove
