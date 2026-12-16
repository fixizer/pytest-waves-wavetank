#!/bin/bash
# The checkouts of the cases of group Y and AL: clones of repo (e8d91e0) with one condition each.
SP=$SP
R=$SP/re8/R
C=$R/clones
make() { rm -rf "$C/$1"; git clone -q "$R/repo" "$C/$1" 2>/dev/null; git -C "$C/$1" -c advice.detachedHead=false checkout -q "$(git -C $R/repo rev-parse HEAD)"; }
make dirty; echo x > $C/dirty/notes.txt
make hidden; echo notes.local >> $C/hidden/.git/info/exclude; echo x > $C/hidden/notes.local
make assume; git -C $C/assume update-index --assume-unchanged README.md
make skip; git -C $C/skip update-index --skip-worktree README.md
make ugitignore; printf '*\n' > $C/ugitignore/tests/.gitignore; echo 'def test_stray(): pass' > $C/ugitignore/tests/test_stray.py
make egginfo; mkdir -p $C/egginfo/tests/x.egg-info; echo 'def test_egg(): pass' > $C/egginfo/tests/x.egg-info/test_stray.py
make pycache; mkdir -p $C/pycache/tests/__pycache__ $C/pycache/src/pytest_waves.egg-info $C/pycache/src/pytest_waves/__pycache__
echo x > $C/pycache/tests/__pycache__/x.cpython-315.pyc; echo x > $C/pycache/src/pytest_waves.egg-info/PKG-INFO; echo x > $C/pycache/src/pytest_waves/__pycache__/y.cpython-315.pyc
make pytestcache; mkdir -p $C/pytestcache/.pytest_cache/v/cache; echo '[]' > $C/pytestcache/.pytest_cache/v/cache/nodeids
make emptydist; mkdir -p $C/emptydist/dist
make buildpycache; mkdir -p $C/buildpycache/build/__pycache__; echo x > $C/buildpycache/build/__pycache__/x.cpython-315.pyc
make claude; mkdir -p $C/claude/.claude; echo '{}' > $C/claude/.claude/settings.local.json
make statuserr; git -C $C/statuserr rev-parse HEAD > $C/statuserr/.git/info/grafts
make venvin; mkdir -p $C/venvin/.venv/bin; echo x > $C/venvin/.venv/pyvenv.cfg
make other; git -C $C/other -c user.name=r -c user.email=r@r commit -q --allow-empty -m other; echo y > $C/other/stray.txt
for d in dirty hidden assume skip ugitignore egginfo pycache pytestcache emptydist buildpycache claude statuserr venvin other; do
  echo "$d: $(git -C $C/$d status --porcelain --untracked-files=all 2>&1 | wc -l) status lines, $(git -C $C/$d ls-files -z --others --ignored --exclude-standard | tr '\0' ' ')"
done
