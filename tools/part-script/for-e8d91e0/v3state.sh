#!/bin/bash
# The helper's inject stateafterfail, then at once the --state form on the same record: it has to show the stand-in.
SP=$SP
PY=$SP/x39/venv/bin/python; P=$SP/re8/P; R=/root/pytest-waves-review-records/re8
cd $P/repo || exit 1
[ -e $SP/re8/mine.running ] && { echo "mine.running exists"; exit 1; }
timeout 300 setsid -w $PY -B docs/design/part_trials.py inject stateafterfail $R/v3b-stateafterfail.txt > $P/out/v3b.out 2>&1; echo "inject: exit $?"
timeout 120 $PY tests/mutation_part.py $R/v3b-stateafterfail.txt --state "after the script failed in its state after" > $P/out/v3b-state.out 2>&1; echo "state form: exit $?"
grep -av "^    \| sample: \|^.\{20\} | " $R/v3b-stateafterfail.txt | cut -c1-200; grep -a -A2 "processes of a check" $R/v3b-stateafterfail.txt | tail -3 | cut -c1-200
for p in $(pgrep -f "part_trials.py standin"); do kill $p && echo "killed the stand-in $p"; done
