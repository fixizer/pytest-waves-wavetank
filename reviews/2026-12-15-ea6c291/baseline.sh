#!/bin/bash
# Baseline of the review of ea6c291: document scripts, the list script, the suite with 3.9.0 and with 3.8.0.
SP=$SP
L=$SP/rea6/logs
touch $SP/rea6/baseline.running
echo "== start $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
cd $SP/x39/repo || exit 1
git rev-parse --short HEAD; git status --porcelain | wc -l
for s in check_docs verify_interface verify_order_hook; do $SP/x39/venv/bin/python -B docs/design/$s.py > $L/$s.log 2>&1; echo "$s exit $? | $(tail -1 $L/$s.log | cut -c1-150)"; done
$SP/x39/venv/bin/python -B tests/mutation_list.py > $L/list.log 2>&1; echo "mutation_list exit $? | $(tail -2 $L/list.log | tr '\n' ' ' | cut -c1-200)"
$SP/x39/venv/bin/python -B tests/mutation_list.py 2884f2d > $L/list-2884f2d.log 2>&1; echo "mutation_list 2884f2d exit $? | $(tail -2 $L/list-2884f2d.log | tr '\n' ' ' | cut -c1-200)"
echo "== suite 3.9.0 $(date -u +%T)"
s=$(date +%s); $SP/x39/venv/bin/python -m pytest -q -p no:cacheprovider -rs > $L/suite-390.log 2>&1; echo "exit $? | $(tail -1 $L/suite-390.log) | seconds $(($(date +%s)-s))"
cd $SP/review || exit 1
git rev-parse --short HEAD; git status --porcelain | wc -l
echo "== suite 3.8.0 $(date -u +%T)"
s=$(date +%s); $SP/review/.venv/bin/python -m pytest -q -p no:cacheprovider -rs > $L/suite-380.log 2>&1; echo "exit $? | $(tail -1 $L/suite-380.log) | seconds $(($(date +%s)-s))"
echo "== end $(date -u +%FT%TZ) load $(cut -d' ' -f1-3 /proc/loadavg)"
git -C $SP/x39/repo status --porcelain | wc -l; git -C $SP/review status --porcelain | wc -l
for f in pytest.ini .pytest.ini pytest.toml .pytest.toml pyproject.toml tox.ini setup.cfg setup.py; do for d in / /tmp; do [ -e "$d/$f" ] && echo "STRAY $d/$f"; done; done
rm -f $SP/rea6/baseline.running
echo "== done"
