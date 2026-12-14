#!/bin/bash
# Baseline of the review of 696098a: document scripts, the suite and the two entries, with 3.9.0 and with 3.8.0.
N1="worker ends with the configuration error itself"
N2="worker writes the configuration error into the channel and ends with it as well"
R=/root/pytest-waves-review-records
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
cd $SP/x39/repo || exit 1
git rev-parse --short HEAD; git status --porcelain | wc -l
for s in check_docs verify_interface verify_order_hook; do $SP/x39/venv/bin/python docs/design/$s.py > $SP/r696/$s.log 2>&1; echo "$s exit $? | $(tail -1 $SP/r696/$s.log | cut -c1-150)"; done
echo "== suite 3.9.0 $(date -u +%T)"
s=$(date +%s); $SP/x39/venv/bin/python -m pytest -q -p no:cacheprovider -rs 2>&1 | tail -3; echo "seconds $(($(date +%s)-s))"
echo "== entries by name with the command of a part, 3.9.0 $(date -u +%T)"
$SP/x39/venv/bin/python tests/mutation_part.py $R/byname-390.txt --nice -10 --cores 4-7 -- "$N1" "$N2" 2>&1 | grep -vE "^\S+ sample:"; echo "exit ${PIPESTATUS[0]}"
cd $SP/review || exit 1
git rev-parse --short HEAD; git status --porcelain | wc -l
echo "== suite 3.8.0 $(date -u +%T)"
s=$(date +%s); $SP/review/.venv/bin/python -m pytest -q -p no:cacheprovider -rs 2>&1 | tail -3; echo "seconds $(($(date +%s)-s))"
echo "== entries by name with the command of a part, 3.8.0 $(date -u +%T)"
$SP/review/.venv/bin/python tests/mutation_part.py $R/byname-380.txt --nice -10 --cores 4-7 -- "$N1" "$N2" 2>&1 | grep -vE "^\S+ sample:"; echo "exit ${PIPESTATUS[0]}"
echo "== end $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
git -C $SP/x39/repo status --porcelain | wc -l; git -C $SP/review status --porcelain | wc -l
for f in pytest.ini .pytest.ini pytest.toml .pytest.toml pyproject.toml tox.ini setup.cfg setup.py; do for d in / /tmp; do [ -e "$d/$f" ] && echo "STRAY $d/$f"; done; done
