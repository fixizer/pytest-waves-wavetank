#!/bin/bash
SP=$SP
cd $SP/review && source .venv/bin/activate
date -u +"start pytest %FT%TZ" > $SP/logs/pytest.log
python -m pytest -q -p no:cacheprovider >> $SP/logs/pytest.log 2>&1; echo "pytest exit $?" >> $SP/logs/pytest.log
date -u +"end pytest %FT%TZ" >> $SP/logs/pytest.log
mapfile -t NAMES < $SP/entries.txt
date -u +"start mutation %FT%TZ" > $SP/logs/mutation-stage.log
python $SP/tools/run_named.py $SP/review "${NAMES[@]}" >> $SP/logs/mutation-stage.log 2>&1; echo "mutation exit $?" >> $SP/logs/mutation-stage.log
date -u +"end mutation %FT%TZ" >> $SP/logs/mutation-stage.log
