#!/bin/bash
# After run1: the evidence of open item 17 and the scenario table, on pytest-xdist 3.9.0, one after the other.
cd $SP/x39/repo || exit 1
echo "== start $(date -u +%FT%TZ)"; uptime
for f in pytest.ini .pytest.ini pytest.toml .pytest.toml pyproject.toml tox.ini setup.cfg setup.py; do for d in / /tmp; do [ -e "$d/$f" ] && echo "STRAY $d/$f"; done; done
$SP/x39/venv/bin/python -m pip install -q pytest-dependency 2>&1 | tail -2
$SP/x39/venv/bin/python -m pip list 2>/dev/null | grep -iE "^(pytest|pytest-xdist|pytest-dependency|pluggy|execnet) "
echo "== group_stop_evidence $(date -u +%T)"
s=$(date +%s); (cd docs/design && $SP/x39/venv/bin/python group_stop_evidence.py); echo "exit $? seconds $(($(date +%s)-s))"
echo "== scenarios $(date -u +%T)"
s=$(date +%s); SCEN_PY=$SP/x39/venv/bin/python SCEN_SRC=$SP/x39/repo/src SCEN_CODES_ONLY=1 $SP/x39/venv/bin/python /scenarios.py > $SP/x39/scen-390.log 2>&1; echo "exit $? seconds $(($(date +%s)-s))"; tail -3 $SP/x39/scen-390.log
echo "== end $(date -u +%FT%TZ)"; uptime; git status --porcelain
for f in pytest.ini .pytest.ini pytest.toml .pytest.toml pyproject.toml tox.ini setup.cfg setup.py; do for d in / /tmp; do [ -e "$d/$f" ] && echo "STRAY $d/$f"; done; done
