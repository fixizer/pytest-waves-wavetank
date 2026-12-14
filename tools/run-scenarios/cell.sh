#!/bin/bash
# usage: cell.sh MUT(e117|e119|late|none) VER(390|380|311) [pytest args...]  -> runs the given tests against the changed copy
SP=$SP
T=$SP/r696/T
MUT=$1; VER=$2; shift 2
case $VER in
  390) PY=$SP/x39/venv/bin/python;;
  380) PY=$SP/review/.venv/bin/python;;
  311) PY=$SP/dr/venv311/bin/python;;
esac
if [ "$MUT" = none ]; then SRC=$T/repo/src; else SRC=$T/mut/$MUT; fi
mkdir -p $T/tmp/$MUT-$VER
cd $T/repo
export PYTHONPATH=$SRC PYTHONDONTWRITEBYTECODE=1 TMPDIR=$T/tmp/$MUT-$VER TEMP=$T/tmp/$MUT-$VER TMP=$T/tmp/$MUT-$VER
echo "cell $MUT $VER: $($PY -c 'import pytest_waves.plugin as m, xdist, pytest, sys; print(m.__file__, "xdist", xdist.__version__, "pytest", pytest.__version__, "python", sys.version.split()[0])')"
$PY -m pytest --no-waves -q -p no:cacheprovider --tb=short -rfE "$@"
echo "cell $MUT $VER exit code $?"
