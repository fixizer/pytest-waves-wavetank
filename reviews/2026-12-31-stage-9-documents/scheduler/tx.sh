#!/bin/sh
# Which options start workers without -n: tx.sh WORK SRC PYTHON...   (SRC has the prototype with both additions; WORK must not exist)
# A run whose workers another scheduler gets ends with exit code 4 there, and a run without workers passes.
set -eu
work=$1; src=$2; shift 2
mkdir -p "$work/p" "$work/t"; cd "$work/p"
cat > pytest.toml <<'X'
[pytest]
waves = ["one", "two"]
waves_default = "one"
X
cat > conftest.py <<'X'
import pytest
from xdist.scheduler import LoadScheduling
class Own(LoadScheduling): pass
@pytest.hookimpl(tryfirst=True)
def pytest_xdist_make_scheduler(config, log): return Own(config, log)
X
cat > test_a.py <<'X'
import pytest
def test_a1(): pass
@pytest.mark.wave("two")
def test_a2(): pass
X
set -f
for python in "$@"; do
    "$python" -c 'import platform, pytest, xdist; print("Python", platform.python_version(), "pytest", pytest.__version__, "pytest-xdist", xdist.__version__)'
    for options in "--tx 2*popen" "-d --tx 2*popen" "--dist load --tx 2*popen" "--dist each --tx 2*popen" "-n0 --tx 2*popen" "-n0" "" "-n2"; do
        code=0
        PYTHONPATH=$src PYTHONDONTWRITEBYTECODE=1 TMPDIR=$work/t "$python" -m pytest -p no:cacheprovider -q --no-header $options > "$work/out" 2>&1 || code=$?
        echo "    [$options] exit code $code, $(grep -oE 'a way of its own|[0-9]+ passed' "$work/out" | head -n 1)"
    done
done
