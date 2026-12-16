#!/bin/bash
# Starts of the narrowed part in my clone with stray files that git does not show, each removed right after.
SP=$SP
PY=$SP/x39/venv/bin/python; P=$SP/re8/P; R=/root/pytest-waves-review-records/re8
cd $P/repo || exit 1
[ -e $SP/re8/mine.running ] && { echo "mine.running exists"; exit 1; }
start() {  # NAME: a start with a time limit; prints the exit code and the refusal or the start
  before=$(ls -d /tmp/*/control /var/tmp/*/control 2>/dev/null | sort)
  timeout 150 $PY tests/mutation_part.py $R/$1.txt --nice -10 --cores 4-7 -- > $P/out/$1.out 2>&1; code=$?
  echo "  $1: exit code $code; $(grep -a "start refused\|^.\{20\} command: " $R/$1.txt | tail -1 | cut -c22-250)"
  grep -a -A3 "^    hidden from" $R/$1.txt | tail -4 | grep -a "^    [^ ]" | grep -av "^    hidden\|^    python:" | cut -c1-120 | sed 's/^/      /'
  sleep 1; after=$(ls -d /tmp/*/control /var/tmp/*/control 2>/dev/null | sort)
  for d in $(comm -13 <(echo "$before") <(echo "$after")); do rm -rf "$(dirname "$d")"; echo "      removed my check directory $(dirname "$d")"; done
}
clean() { git status --porcelain --untracked-files=all | wc -l | sed 's/^/      status lines after cleaning: /'; git ls-files -z --others --ignored --exclude-standard --directory | tr '\0' ' ' | sed 's/^/      ignored after cleaning: /'; echo; }
echo "== f11 an untracked tests/.gitignore that ignores itself and a stray test beside it"
printf '*\n' > tests/.gitignore; echo "def test_stray(): pass" > tests/test_stray.py
start f11-untracked-gitignore; rm -f tests/.gitignore tests/test_stray.py; clean
echo "== f12 a stray test below tests/x.egg-info/"
mkdir -p tests/x.egg-info; echo "def test_egg(): pass" > tests/x.egg-info/test_stray.py
start f12-egg-info; rm -rf tests/x.egg-info; clean
echo "== f13 a .pytest_cache/ of a plain run (made by hand as pytest makes it)"
mkdir -p .pytest_cache/v/cache; printf '# Created by pytest automatically.\n*\n' > .pytest_cache/.gitignore; echo '{}' > .pytest_cache/v/cache/nodeids
start f13-pytest-cache; rm -rf .pytest_cache; clean
echo "== f14 what pip install -e . and a run with -p no:cacheprovider leave: src/pytest_waves.egg-info/ and __pycache__/"
mkdir -p src/pytest_waves.egg-info tests/__pycache__ src/pytest_waves/__pycache__; for f in PKG-INFO SOURCES.txt entry_points.txt top_level.txt; do echo x > src/pytest_waves.egg-info/$f; done
echo x > tests/__pycache__/conftest.cpython-315-pytest-9.2.0.pyc; echo x > src/pytest_waves/__pycache__/plugin.cpython-315.pyc
start f14-after-install-like; clean
echo "== f15 the same, and a directory whose only content is __pycache__/ (tests/gone/, as a checkout that removed its tests leaves it)"
mkdir -p tests/gone/__pycache__; echo x > tests/gone/__pycache__/test_gone.cpython-315-pytest-9.2.0.pyc
start f15-pycache-only-directory; rm -rf tests/gone src/pytest_waves.egg-info tests/__pycache__ src/pytest_waves/__pycache__; clean
echo "== f16 a file named __pycache__ (not a directory) beside the tests"
echo x > tests/__pycache__
start f16-pycache-file; rm -f tests/__pycache__; clean
