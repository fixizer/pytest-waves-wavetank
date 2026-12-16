#!/bin/bash
# My own injections (inject.py), one at a time, in my narrowed clone.
SP=$SP
PY=$SP/x39/venv/bin/python; P=$SP/re8/P
cd $P || exit 1
for pair in "$@"; do
  name=${pair%%:*}; point=${pair#*:}
  echo "===== $name ($point) $(date -u +%T)"
  timeout 400 $PY -B tools/injrun.py $name $point 2>&1 | cut -c1-260
done
echo "===== end $(date -u +%T)"
