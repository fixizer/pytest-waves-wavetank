#!/bin/bash
# refusals.sh: (f) each reason of the refusal with the narrowed check of my clone, and --start-anyway.
SP=$SP
P=$SP/rea6/P; R=/root/pytest-waves-review-records/rea6; PY=$SP/x39/venv/bin/python
cd $P/repo || exit 1
say() { echo "[$(date -u +%T)] $*"; }
reason() { grep -a "start refused\|started with --start-anyway although" "$1" | tail -1 | cut -c22-260; }
touch untracked.txt
$PY tests/mutation_part.py $R/f1-untracked.txt --nice -10 --cores 4-7 -- > /dev/null 2>&1; say "an untracked file: exit $?; $(reason $R/f1-untracked.txt)"
before=$(ls -d /tmp/*/control 2>/dev/null)
$PY tests/mutation_part.py $R/f1b-anyway.txt --start-anyway --nice -10 --cores 4-7 -- > /dev/null 2>&1; say "the same with --start-anyway: exit $?; $(reason $R/f1b-anyway.txt); $(grep -a '    started with' $R/f1b-anyway.txt | head -1 | cut -c5-120)"
rm untracked.txt
echo "hidden-by-exclude.txt" >> .git/info/exclude; touch hidden-by-exclude.txt
$PY tests/mutation_part.py $R/f2-exclude.txt --nice -10 --cores 4-7 -- > /dev/null 2>&1; say "a file hidden by .git/info/exclude: exit $?; $(reason $R/f2-exclude.txt); $(grep -a -A1 '    hidden from' $R/f2-exclude.txt | tail -1)"
rm hidden-by-exclude.txt; sed -i '$d' .git/info/exclude
git update-index --assume-unchanged README.md; echo x >> README.md
$PY tests/mutation_part.py $R/f3-assume.txt --nice -10 --cores 4-7 -- > /dev/null 2>&1; say "a changed file marked assume-unchanged: exit $?; $(reason $R/f3-assume.txt); $(grep -a -A1 '    hidden from' $R/f3-assume.txt | tail -1)"
git checkout -q README.md 2>/dev/null; git update-index --no-assume-unchanged README.md; git checkout -q README.md
git update-index --skip-worktree README.md; echo x >> README.md
$PY tests/mutation_part.py $R/f3b-skip.txt --nice -10 --cores 4-7 -- > /dev/null 2>&1; say "a changed file marked skip-worktree: exit $?; $(reason $R/f3b-skip.txt); $(grep -a -A1 '    hidden from' $R/f3b-skip.txt | tail -1)"
git update-index --no-skip-worktree README.md; git checkout -q README.md
say "the tree now: $(git status --porcelain --untracked-files=all | wc -l) lines; marked: $(git ls-files -v | grep -c '^[a-zS]')"
F=$R/faketmp-f; mkdir -p $F/sub; echo "[tox]" > $F/tox.ini
$PY docs/design/part_trials.py tempdir $F/sub $R/f4-file.txt --nice -10 --cores 4-7 -- > /dev/null 2>&1; say "a tox.ini above the temporary directory (given): exit $?; $(reason $R/f4-file.txt)"
rm $F/tox.ini; mkdir -p $F/sub/tmpleft/control
$PY docs/design/part_trials.py tempdir $F/sub $R/f5-directory.txt --nice -10 --cores 4-7 -- > /dev/null 2>&1; say "a directory of a check (given): exit $?; $(reason $R/f5-directory.txt)"
rm -rf $F/sub/tmpleft
say "first lines of the helper's records: $(head -1 $R/f4-file.txt | cut -c22-200)"
after=$(ls -d /tmp/*/control 2>/dev/null)
for d in $after; do case " $before " in *" $d "*) ;; *) rm -rf "$(dirname $d)"; say "removed $(dirname $d)";; esac; done
git status --porcelain --untracked-files=all | head -3
