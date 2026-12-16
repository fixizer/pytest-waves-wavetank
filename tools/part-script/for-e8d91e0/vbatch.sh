#!/bin/bash
# The helper's own injections of plan trials (v) and (w), in my narrowed clone, one at a time.
SP=$SP
PY=$SP/x39/venv/bin/python; P=$SP/re8/P
cd $P || exit 1
for pair in v1-betweenloop:betweenloop v2-reader:reader v3-stateafterfail:stateafterfail v4-failinside:failinside v6-signalinfail:signalinfail w1-early:early w2-stateafter:stateafter; do
  name=${pair%%:*}; point=${pair##*:}
  echo "===== $name ($point) $(date -u +%T)"
  HELPER=1 timeout 400 $PY -B tools/injrun.py $name $point 2>&1 | cut -c1-260
done
echo "===== v5-failblocked (samplerfail under blocked pipe none) $(date -u +%T)"
R=/root/pytest-waves-review-records/re8
cd $P/repo && timeout 400 $PY -B $P/tools/wrap.py -- $PY -B docs/design/part_trials.py blocked pipe none $R/v5-failblocked.txt -- $PY -B docs/design/part_trials.py inject samplerfail $R/v5-failblocked.txt 2>&1 | cut -c1-260
echo "===== end $(date -u +%T)"
