#!/bin/bash
SP=$SP
cd $SP/review && source .venv/bin/activate
date -u +"start pytest %FT%TZ" > $SP/logs/f-pytest.log
python -m pytest -q -p no:cacheprovider >> $SP/logs/f-pytest.log 2>&1; echo "pytest exit $?" >> $SP/logs/f-pytest.log
mapfile -t NAMES < $SP/entries-f.txt
date -u +"start %FT%TZ" > $SP/logs/f-mutation.log
python -u $SP/tools/run_named.py $SP/review "${NAMES[@]}" >> $SP/logs/f-mutation.log 2>&1; echo "exit $?" >> $SP/logs/f-mutation.log
date -u +"end %FT%TZ" >> $SP/logs/f-mutation.log
date -u +"start %FT%TZ" > $SP/logs/f-mutation-extra.log
python -u $SP/tools/run_extra.py $SP/review $SP/extra-f.json >> $SP/logs/f-mutation-extra.log 2>&1; echo "exit $?" >> $SP/logs/f-mutation-extra.log
date -u +"end %FT%TZ" >> $SP/logs/f-mutation-extra.log
df -h /tmp | tail -1 >> $SP/logs/f-mutation-extra.log
