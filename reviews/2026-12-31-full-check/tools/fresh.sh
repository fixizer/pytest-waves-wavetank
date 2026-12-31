#!/bin/bash
# fresh.sh VERSION PYTHON DIR [N]: a release from PyPI in a fresh environment, with the tests of its tag.  DIR must not exist.
# Tells the versions, where the plugin comes from, and how the tests ended.  N: processes of pytest-xdist (8 when left out).
set -e
V=$1; P=$2; D=$3; N=${4:-8}
[ ! -e "$D" ] || { echo "$D is there already"; exit 2; }
mkdir -p "$D/tmp" "$D/empty"
unset PYTHONPATH PYTEST_ADDOPTS PYTEST_PLUGINS; export PYTHONDONTWRITEBYTECODE=1
"$P" -m venv "$D/env"
"$D/env/bin/python" -m pip install -q --disable-pip-version-check --no-cache-dir --index-url https://pypi.org/simple "pytest-waves==$V" pytest-xdist
"$D/env/bin/python" -V; "$D/env/bin/python" -m pip --disable-pip-version-check list --format freeze
git clone -q -c advice.detachedHead=false --depth 1 --branch "v$V" https://github.com/fixizer/pytest-waves "$D/tree"
echo "tree: $(git -C "$D/tree" rev-parse HEAD)"
# the files of the plugin that pip installed, beside those of the tag
diff -r -x __pycache__ "$D/tree/src/pytest_waves" "$("$D/env/bin/python" -I -c 'import pytest_waves, pathlib; print(pathlib.Path(pytest_waves.__file__).parent)')" && echo "the installed plugin is that of the tag"
cd "$D/tree"
"$D/env/bin/python" -c 'import pytest_waves; print("the plugin comes from", pytest_waves.__file__)'
TMPDIR=$D/tmp "$D/env/bin/python" -m pytest --no-waves -p no:cacheprovider --tb=short -rfEs -n "$N" > "$D/out.txt" 2>&1 && s=0 || s=$?
echo "exit $s: $(tail -n 1 "$D/out.txt")"
git status --short | head
