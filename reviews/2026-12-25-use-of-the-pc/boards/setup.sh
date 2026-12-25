#!/bin/bash
# setup.sh COMMIT: finishes DIR (default /root/pytest-waves-boards), into which put.sh has copied a clone at COMMIT: a
# Python 3.15.2 and an environment of its own. It writes nothing outside DIR (but /tmp) and does not touch what is there.
#   ssh BOARD 'bash -s' -- COMMIT < setup.sh
# The same DIR on every machine: `pip list` names the path of the clone, and tests/mutation_records.py compares it.
set -eu
commit=${1:?COMMIT}; D=${DIR:-/root/pytest-waves-boards}
[ -e "$D/ready" ] && { echo "is ready already: $(cat "$D/ready")"; exit 0; }
[ "$(ls -A "$D" 2>/dev/null)" = clone ] || { echo "refused: $D does not hold the clone alone; look at it first"; exit 1; }
[ "$(cut -c1-${#commit} "$D/clone/.git/HEAD")" = "$commit" ] || { echo "refused: the clone is not at $commit"; exit 1; }
[ "$(stat -f -c %T /tmp)" = tmpfs ] || { echo "refused: /tmp is not in memory (tmpfs) on this machine"; exit 1; }
mkdir -p "$D/bin"; exec 9>"$D/lock"; flock -n 9 || exit 1
# The boards run from an SD card: no caches of uv and pip, and /tmp has to be in memory, or every run of the tests writes to the card.
export UV_PYTHON_INSTALL_DIR=$D/python UV_NO_CACHE=1 PIP_NO_CACHE_DIR=1 UV_PYTHON_PREFERENCE=only-managed
curl -LsSf https://astral.sh/uv/0.14.0/install.sh | env UV_UNMANAGED_INSTALL="$D/bin" sh > "$D/uv.log" 2>&1
"$D/bin/uv" python install --no-bin 3.15.2 >> "$D/uv.log" 2>&1
py=$("$D/bin/uv" python find 3.15.2)
# Without this every run compiles pdb, unittest and others anew, since the runs of the check write no bytecode.
"$py" -m compileall -q "$("$py" -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')" > /dev/null 2>&1 || true   # it holds files that are no valid Python on purpose
"$py" -m venv "$D/env"
"$D/env/bin/python" -m pip install -q pip==26.3
"$D/env/bin/python" -m pip install -q execnet==2.1.2 iniconfig==2.3.1 packaging==26.4 pluggy==1.7.0 Pygments==2.21.1 pytest==9.2.0 pytest-xdist==3.9.0 -e "$D/clone"
{ "$D/env/bin/python" -V; cut -c1-7 "$D/clone/.git/HEAD"; "$D/env/bin/python" -m pip list --format=freeze; } | tr '\n' ' ' > "$D/ready"
cat "$D/ready"; echo
