#!/bin/bash
# The checkouts of the cases of group Y and AL: clones of repo (e8d91e0) with one condition each.
SP=$SP
R=$SP/r32/R
C=$R/clones
make() { rm -rf "$C/$1"; git clone -q "$R/repo" "$C/$1" 2>/dev/null; git -C "$C/$1" -c advice.detachedHead=false checkout -q "$(git -C $R/repo rev-parse HEAD)"; }
# new for 322bc21 (4.4, 4.3): directories that git names as one entry, and a list without an entry
make pycacheonly; mkdir -p $C/pycacheonly/tests/gone/__pycache__; echo x > $C/pycacheonly/tests/gone/__pycache__/x.cpython-315.pyc
make emptydir; mkdir -p $C/emptydir/tests/emptydir
make besideempty; mkdir -p $C/besideempty/tests/gone2/__pycache__ $C/besideempty/tests/gone2/e; echo x > $C/besideempty/tests/gone2/__pycache__/x.cpython-315.pyc
make egginfodir; mkdir -p $C/egginfodir/src/pytest_waves.egg-info; echo x > $C/egginfodir/src/pytest_waves.egg-info/PKG-INFO
make venvpycache; mkdir -p $C/venvpycache/.venv/__pycache__; echo x > $C/venvpycache/.venv/__pycache__/x.pyc
make emptylist; sed -i 's/^if __name__ == "__main__":$/MUTATIONS = []\n\n\nif __name__ == "__main__":/' $C/emptylist/tests/mutation_check.py
git -C $C/emptylist -c user.name=r -c user.email=r@r commit -q -am "empty list before the main"
make emptylist2; printf '\nMUTATIONS = []\n' >> $C/emptylist2/tests/mutation_check.py
git -C $C/emptylist2 -c user.name=r -c user.email=r@r commit -q -am "empty list after the main"
for d in pycacheonly emptydir besideempty egginfodir venvpycache emptylist emptylist2; do
  echo "$d: $(git -C $C/$d status --porcelain --untracked-files=all 2>&1 | wc -l) status lines, directory: $(git -C $C/$d ls-files -z --others --ignored --exclude-standard --directory | tr '\0' ' ')"
done
for d in emptydist buildpycache pycache egginfo; do echo "$d: directory: $(git -C $C/$d ls-files -z --others --ignored --exclude-standard --directory | tr '\0' ' ')"; done
