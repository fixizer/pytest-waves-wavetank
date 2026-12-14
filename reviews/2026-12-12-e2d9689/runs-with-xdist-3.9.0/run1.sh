#!/bin/bash
cd $SP/x39/repo || exit 1
echo "== start $(date -u +%FT%TZ)"; uptime; df -h /tmp | tail -1; git rev-parse --short HEAD; git status --porcelain; $SP/x39/venv/bin/python -m pip list 2>/dev/null | grep -iE "^(pytest|pytest-xdist|pluggy|execnet) "
for f in pytest.ini .pytest.ini pytest.toml .pytest.toml pyproject.toml tox.ini setup.cfg setup.py; do for d in / /tmp; do [ -e "$d/$f" ] && echo "STRAY $d/$f"; done; done
echo "== suite $(date -u +%T)"
s=$(date +%s); $SP/x39/venv/bin/python -m pytest -q -p no:cacheprovider 2>&1 | tail -4; echo "suite seconds: $(($(date +%s)-s))"
echo "== entries by name $(date -u +%T)"
$SP/x39/venv/bin/python tests/mutation_check.py "worker ends with the configuration error itself" "worker keeps the configuration error to itself" "no error for a worker that went down without a crash item" "error reported for a worker that exits normally" "error reported for a worker that has a crash item" "configuration error of a worker read as nothing" 2>&1 | while IFS= read -r l; do printf "%s %s\n" "$(date -u +%H:%M:%S)" "$l"; done
echo "== end $(date -u +%FT%TZ)"; uptime; git status --porcelain
for f in pytest.ini .pytest.ini pytest.toml .pytest.toml pyproject.toml tox.ini setup.cfg setup.py; do for d in / /tmp; do [ -e "$d/$f" ] && echo "STRAY $d/$f"; done; done
