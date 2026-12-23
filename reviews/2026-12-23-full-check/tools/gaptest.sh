#!/bin/bash
# gaptest.sh ID TEST_FILE: run one test file against the unchanged copy and against the changed copy of survivor ID.
SP=$SP
ID=$1; T=$(realpath "$2"); D=$(dirname "$T"); W=$(mktemp -d $SP/chk/tmp/gap-XXXXXX); mkdir $W/tmp
[ -e $D/conftest.py ] || cp $SP/review/tests/conftest.py $D/conftest.py
printf '[pytest]\n' > $D/tox.ini
for v in plain $ID; do
  echo "=== $v"
  (cd $D && TMPDIR=$W/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$SP/chk/copies/$v timeout 300 nice -n 5 ${PY:-$SP/venv39/bin/python} -m pytest --no-waves -q -p no:cacheprovider --rootdir $D -c $D/tox.ini --tb=short "$T" 2>&1 | grep -v "RuntimeWarning" | tail -${TAILN:-25})
done
