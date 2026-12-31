#!/bin/sh
# A release whose push of main is refused, in local repositories: with two commands in a row the tag goes out alone, with && it does not.
# refused_push.sh DIRECTORY (new)
set -e
mkdir "$1"; cd "$1"
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid
git init -q --bare -b main origin.git; git init -q -b main one; cd one; git remote add origin ../origin.git
echo 1 > f; git add f; git commit -q -m first; git push -q origin main
git switch -q -c release-1; echo 2 > f; git commit -q -am release; id=$(git rev-parse HEAD); git push -q origin release-1
cd ..; git clone -q origin.git two; cd two; echo x > g; git add g; git commit -q -m "main moves"; git push -q origin main; cd ../one
git tag -a v1 -m "x 1" "$id"
set +e
echo "== two commands in a row"
git push -q origin "$id:refs/heads/main" 2>/dev/null; echo "push of main: exit $?"
git push -q origin refs/tags/v1 2>/dev/null; echo "push of the tag: exit $?"
git ls-remote origin | sed 's/^\(.......\)[0-9a-f]*/\1/'
git push -q origin :refs/tags/v1
echo "== joined with &&"
git push -q origin "$id:refs/heads/main" 2>/dev/null && git push -q origin refs/tags/v1 2>/dev/null; echo "exit $?"
git ls-remote origin | sed 's/^\(.......\)[0-9a-f]*/\1/'
