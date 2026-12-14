#!/bin/bash
# usage: run.sh VER(390|380|311) SRC(none|e117|e119|late|<dir>) PROJECT [pytest args...]  -> one run of a scratch project, at most 40 s
SP=$SP
T=$SP/r696/T
VER=$1; MUT=$2; PROJ=$3; shift 3
case $VER in
  390) PY=$SP/x39/venv/bin/python;;
  380) PY=$SP/review/.venv/bin/python;;
  311) PY=$SP/dr/venv311/bin/python;;
esac
case $MUT in
  none) SRC=$T/repo/src;;
  /*) SRC=$MUT;;
  *) SRC=$T/mut/$MUT;;
esac
cd $PROJ
export PYTHONPATH=$SRC${EXTRA_PATH:+:$EXTRA_PATH} PYTHONDONTWRITEBYTECODE=1 TMPDIR=$T/tmp/scratch
timeout ${LIMIT:-40} $PY -m pytest -p no:cacheprovider "$@"
echo "EXIT CODE $?"
